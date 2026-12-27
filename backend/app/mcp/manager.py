"""Real FastMCP Client Manager for STDIO and Streamable HTTP MCP servers."""

from __future__ import annotations

import asyncio
import datetime
import json
import sys
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from fastmcp import Client
from fastmcp.client.transports import StdioTransport, StreamableHttpTransport
from sqlalchemy import select

from backend.app.config import MCP_SERVERS_DIR, NEXUS_MCP_URL, ROOT_DIR
from backend.app.database.models import McpServerRecord
from backend.app.database.session import AsyncSessionLocal
from backend.app.events.bus import event_bus


@dataclass
class McpServerRuntime:
    server_id: str
    name: str
    transport: str
    command: str = ""
    args: list[str] = field(default_factory=list)
    env: dict[str, str] = field(default_factory=dict)
    cwd: str = ""
    url: str = ""
    headers: dict[str, str] = field(default_factory=dict)
    auto_connect: bool = False
    connected: bool = False
    status: str = "DISCONNECTED"
    last_error: str = ""
    latency_ms: float = 0.0
    last_checked: str = ""
    tools: list[dict[str, Any]] = field(default_factory=list)
    resources: list[dict[str, Any]] = field(default_factory=list)
    prompts: list[dict[str, Any]] = field(default_factory=list)
    call_count: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "server_id": self.server_id,
            "name": self.name,
            "transport": self.transport,
            "command": self.command,
            "args": self.args,
            "env": {k: "***" for k in self.env},
            "cwd": self.cwd,
            "url": self.url,
            "headers": {k: "***" for k in self.headers},
            "auto_connect": self.auto_connect,
            "connected": self.connected,
            "status": self.status,
            "last_error": self.last_error,
            "latency_ms": self.latency_ms,
            "last_checked": self.last_checked,
            "tools": self.tools,
            "resources": self.resources,
            "prompts": self.prompts,
            "tool_count": len(self.tools),
            "call_count": self.call_count,
        }


class McpManager:
    """Manages real FastMCP server connections, discovery, health checks, and tool calls."""

    def __init__(self) -> None:
        self._servers: dict[str, McpServerRuntime] = {}
        self._lock = asyncio.Lock()

    async def initialize(self) -> None:
        await self._seed_defaults()
        await self.load_from_db()
        # Attempt auto-connect for servers flagged auto_connect=True or local NEXUS HTTP bus if reachable
        for srv in list(self._servers.values()):
            if srv.auto_connect:
                await self.connect(srv.server_id)
            elif srv.server_id == "nexus-http-bus":
                try:
                    await asyncio.wait_for(self.connect(srv.server_id), timeout=3.0)
                except Exception:
                    pass

    async def _seed_defaults(self) -> None:
        async with AsyncSessionLocal() as session:
            existing = (await session.execute(select(McpServerRecord))).scalars().all()
            if existing:
                return
            workspace_srv = MCP_SERVERS_DIR / "workspace_tools_mcp.py"
            nexus_main = ROOT_DIR / "main.py"
            defaults = [
                McpServerRecord(
                    id="workspace-tools",
                    name="workspace-tools",
                    transport="stdio",
                    command=sys.executable,
                    args_json=json.dumps([str(workspace_srv)]),
                    env_json="{}",
                    cwd=str(ROOT_DIR),
                    url="",
                    headers_json="{}",
                    auto_connect=True,
                ),
                McpServerRecord(
                    id="nexus-scifi-controller",
                    name="nexus-scifi-controller",
                    transport="stdio",
                    command=sys.executable,
                    args_json=json.dumps([str(nexus_main), "--stdio"]),
                    env_json="{}",
                    cwd=str(ROOT_DIR),
                    url="",
                    headers_json="{}",
                    auto_connect=False,
                ),
                McpServerRecord(
                    id="nexus-http-bus",
                    name="nexus-http-bus",
                    transport="streamable_http",
                    command="",
                    args_json="[]",
                    env_json="{}",
                    cwd="",
                    url=NEXUS_MCP_URL,
                    headers_json="{}",
                    auto_connect=False,
                ),
            ]
            for d in defaults:
                session.add(d)
            await session.commit()

    async def load_from_db(self) -> None:
        async with AsyncSessionLocal() as session:
            rows = (await session.execute(select(McpServerRecord))).scalars().all()
        async with self._lock:
            for r in rows:
                if r.id not in self._servers:
                    self._servers[r.id] = McpServerRuntime(
                        server_id=r.id,
                        name=r.name,
                        transport=r.transport,
                        command=r.command,
                        args=json.loads(r.args_json or "[]"),
                        env=json.loads(r.env_json or "{}"),
                        cwd=r.cwd,
                        url=r.url,
                        headers=json.loads(r.headers_json or "{}"),
                        auto_connect=r.auto_connect,
                    )

    def _build_client(self, srv: McpServerRuntime) -> Client:
        if srv.transport == "streamable_http":
            if not srv.url:
                raise ValueError("Streamable HTTP server requires a URL.")
            transport = StreamableHttpTransport(url=srv.url, headers=srv.headers or None)
            return Client(transport, timeout=20.0)
        if srv.transport == "stdio":
            if not srv.command:
                raise ValueError("STDIO MCP server requires a command.")
            transport = StdioTransport(
                command=srv.command,
                args=srv.args,
                env=srv.env or None,
                cwd=srv.cwd or str(ROOT_DIR),
            )
            return Client(transport, timeout=20.0)
        raise ValueError(f"Unsupported MCP transport: {srv.transport}")

    async def register_server(self, data: dict[str, Any]) -> dict[str, Any]:
        server_id = data.get("server_id") or data["name"].lower().replace(" ", "-")
        async with AsyncSessionLocal() as session:
            existing = (
                await session.execute(select(McpServerRecord).where(McpServerRecord.id == server_id))
            ).scalar_one_or_none()
            if existing:
                existing.name = data["name"]
                existing.transport = data.get("transport", "stdio")
                existing.command = data.get("command", "")
                existing.args_json = json.dumps(data.get("args", []))
                existing.env_json = json.dumps(data.get("env", {}))
                existing.cwd = data.get("cwd", "")
                existing.url = data.get("url", "")
                existing.headers_json = json.dumps(data.get("headers", {}))
                existing.auto_connect = bool(data.get("auto_connect", False))
            else:
                session.add(
                    McpServerRecord(
                        id=server_id,
                        name=data["name"],
                        transport=data.get("transport", "stdio"),
                        command=data.get("command", ""),
                        args_json=json.dumps(data.get("args", [])),
                        env_json=json.dumps(data.get("env", {})),
                        cwd=data.get("cwd", ""),
                        url=data.get("url", ""),
                        headers_json=json.dumps(data.get("headers", {})),
                        auto_connect=bool(data.get("auto_connect", False)),
                    )
                )
            await session.commit()

        async with self._lock:
            self._servers[server_id] = McpServerRuntime(
                server_id=server_id,
                name=data["name"],
                transport=data.get("transport", "stdio"),
                command=data.get("command", ""),
                args=data.get("args", []),
                env=data.get("env", {}),
                cwd=data.get("cwd", ""),
                url=data.get("url", ""),
                headers=data.get("headers", {}),
                auto_connect=bool(data.get("auto_connect", False)),
            )
        if data.get("auto_connect"):
            return await self.connect(server_id)
        return self._servers[server_id].to_dict()

    async def import_json_config(self, mcp_servers: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
        results = []
        for name, cfg in mcp_servers.items():
            transport = "streamable_http" if cfg.get("url") else "stdio"
            res = await self.register_server(
                {
                    "server_id": name.lower().replace(" ", "-"),
                    "name": name,
                    "transport": transport,
                    "command": cfg.get("command", ""),
                    "args": cfg.get("args", []),
                    "env": cfg.get("env", {}),
                    "cwd": cfg.get("cwd", ""),
                    "url": cfg.get("url", ""),
                    "headers": cfg.get("headers", {}),
                    "auto_connect": True,
                }
            )
            results.append(res)
        return results

    async def delete_server(self, server_id: str) -> bool:
        await self.disconnect(server_id)
        async with AsyncSessionLocal() as session:
            rec = (
                await session.execute(select(McpServerRecord).where(McpServerRecord.id == server_id))
            ).scalar_one_or_none()
            if rec:
                await session.delete(rec)
                await session.commit()
        async with self._lock:
            return self._servers.pop(server_id, None) is not None

    async def connect(self, server_id: str) -> dict[str, Any]:
        srv = self._servers.get(server_id)
        if not srv:
            raise KeyError(f"MCP server '{server_id}' not found")
        t0 = time.perf_counter()
        try:
            client = self._build_client(srv)
            async with client:
                try:
                    await client.ping()
                except Exception:
                    pass
                tools_raw = await client.list_tools()
                try:
                    resources_raw = await client.list_resources()
                except Exception:
                    resources_raw = []
                try:
                    prompts_raw = await client.list_prompts()
                except Exception:
                    prompts_raw = []

            srv.tools = [
                {
                    "name": t.name,
                    "description": t.description or "",
                    "inputSchema": getattr(t, "input_schema", None) or getattr(t, "inputSchema", {}) or {},
                    "server_id": srv.server_id,
                    "server_name": srv.name,
                }
                for t in tools_raw
            ]
            srv.resources = [
                {
                    "uri": str(r.uri),
                    "name": getattr(r, "name", str(r.uri)),
                    "description": getattr(r, "description", "") or "",
                    "mimeType": getattr(r, "mimeType", "") or "",
                }
                for r in resources_raw
            ]
            srv.prompts = [
                {
                    "name": p.name,
                    "description": getattr(p, "description", "") or "",
                    "arguments": [
                        {"name": a.name, "description": getattr(a, "description", ""), "required": bool(getattr(a, "required", False))}
                        for a in (getattr(p, "arguments", None) or [])
                    ],
                }
                for p in prompts_raw
            ]
            srv.connected = True
            srv.status = "CONNECTED"
            srv.last_error = ""
            srv.latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
            srv.last_checked = datetime.datetime.now(datetime.timezone.utc).isoformat()
            await event_bus.emit(
                "mcp_connected",
                payload={
                    "server_id": srv.server_id,
                    "name": srv.name,
                    "transport": srv.transport,
                    "tool_count": len(srv.tools),
                    "latency_ms": srv.latency_ms,
                },
            )
        except Exception as exc:
            srv.connected = False
            srv.status = "ERROR"
            srv.last_error = f"{type(exc).__name__}: {exc}"
            srv.latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
            srv.last_checked = datetime.datetime.now(datetime.timezone.utc).isoformat()
            await event_bus.emit(
                "mcp_disconnected",
                payload={"server_id": srv.server_id, "name": srv.name, "error": srv.last_error},
            )
        return srv.to_dict()

    async def disconnect(self, server_id: str) -> dict[str, Any]:
        srv = self._servers.get(server_id)
        if not srv:
            raise KeyError(f"MCP server '{server_id}' not found")
        srv.connected = False
        srv.status = "DISCONNECTED"
        srv.last_error = ""
        await event_bus.emit("mcp_disconnected", payload={"server_id": srv.server_id, "name": srv.name})
        return srv.to_dict()

    async def call_tool(
        self,
        server_id: str,
        tool_name: str,
        arguments: dict[str, Any] | None = None,
        *,
        workflow_id: str = "",
        execution_id: str = "",
        node_id: str = "",
    ) -> dict[str, Any]:
        srv = self._servers.get(server_id)
        if not srv:
            return {"ok": False, "error": f"MCP server '{server_id}' not found"}

        t0 = time.perf_counter()
        await event_bus.emit(
            "tool_call_started",
            workflow_id=workflow_id,
            execution_id=execution_id,
            node_id=node_id,
            payload={"server_id": server_id, "server_name": srv.name, "tool_name": tool_name, "arguments": arguments or {}},
        )
        try:
            client = self._build_client(srv)
            async with client:
                res = await client.call_tool(tool_name, arguments or {}, raise_on_error=False)
            srv.connected = True
            srv.status = "CONNECTED"
            srv.call_count += 1
            duration_ms = round((time.perf_counter() - t0) * 1000.0, 2)

            content_items: list[Any] = []
            for item in getattr(res, "content", []) or []:
                text = getattr(item, "text", None)
                if text is not None:
                    try:
                        content_items.append(json.loads(text))
                    except Exception:
                        content_items.append(text)
                else:
                    content_items.append(str(item))
            structured = getattr(res, "structured_content", None) or getattr(res, "data", None)
            is_error = bool(getattr(res, "is_error", False))
            output = structured if structured is not None else (content_items[0] if len(content_items) == 1 else content_items)

            await event_bus.emit(
                "tool_call_completed",
                workflow_id=workflow_id,
                execution_id=execution_id,
                node_id=node_id,
                payload={
                    "server_id": server_id,
                    "tool_name": tool_name,
                    "duration_ms": duration_ms,
                    "ok": not is_error,
                },
            )
            return {
                "ok": not is_error,
                "server_id": server_id,
                "tool_name": tool_name,
                "duration_ms": duration_ms,
                "output": output,
            }
        except Exception as exc:
            duration_ms = round((time.perf_counter() - t0) * 1000.0, 2)
            err = f"{type(exc).__name__}: {exc}"
            await event_bus.emit(
                "execution_error",
                workflow_id=workflow_id,
                execution_id=execution_id,
                node_id=node_id,
                payload={"server_id": server_id, "tool_name": tool_name, "error": err},
            )
            return {"ok": False, "server_id": server_id, "tool_name": tool_name, "duration_ms": duration_ms, "error": err}

    async def read_resource(self, server_id: str, uri: str) -> dict[str, Any]:
        srv = self._servers.get(server_id)
        if not srv:
            return {"ok": False, "error": f"MCP server '{server_id}' not found"}
        try:
            client = self._build_client(srv)
            async with client:
                contents = await client.read_resource(uri)
            return {"ok": True, "uri": uri, "contents": [getattr(c, "text", str(c)) for c in contents]}
        except Exception as exc:
            return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}

    async def get_prompt(self, server_id: str, prompt_name: str, arguments: dict[str, str] | None = None) -> dict[str, Any]:
        srv = self._servers.get(server_id)
        if not srv:
            return {"ok": False, "error": f"MCP server '{server_id}' not found"}
        try:
            client = self._build_client(srv)
            async with client:
                res = await client.get_prompt(prompt_name, arguments or {})
            messages = [{"role": getattr(m, "role", "user"), "content": str(getattr(m, "content", ""))} for m in res.messages]
            return {"ok": True, "prompt_name": prompt_name, "messages": messages}
        except Exception as exc:
            return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}

    def list_servers(self) -> list[dict[str, Any]]:
        return [s.to_dict() for s in self._servers.values()]

    def list_all_tools(self) -> list[dict[str, Any]]:
        tools: list[dict[str, Any]] = []
        for s in self._servers.values():
            if s.connected:
                tools.extend(s.tools)
        return tools

    def get_server(self, server_id: str) -> McpServerRuntime | None:
        return self._servers.get(server_id)

    def find_tool_server(self, tool_name: str) -> McpServerRuntime | None:
        for s in self._servers.values():
            if s.connected and any(t["name"] == tool_name for t in s.tools):
                return s
        return None


mcp_manager = McpManager()
