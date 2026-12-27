"""FastAPI routes for FastMCP server management, tool discovery, execution, and topology."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException

from backend.app.mcp.manager import mcp_manager
from backend.app.schemas.workflow import (
    McpJsonImportSchema,
    McpServerCreateSchema,
    McpToolCallSchema,
)

router = APIRouter(prefix="/api/mcp", tags=["mcp"])


@router.get("/servers")
async def list_servers() -> dict[str, Any]:
    return {"servers": mcp_manager.list_servers()}


@router.post("/servers")
async def create_or_update_server(body: McpServerCreateSchema) -> dict[str, Any]:
    srv = await mcp_manager.register_server(body.model_dump())
    return {"ok": True, "server": srv}


@router.post("/import")
async def import_json_config(body: McpJsonImportSchema) -> dict[str, Any]:
    servers = await mcp_manager.import_json_config(body.mcpServers)
    return {"ok": True, "servers": servers}


@router.delete("/servers/{server_id}")
async def delete_server(server_id: str) -> dict[str, Any]:
    ok = await mcp_manager.delete_server(server_id)
    if not ok:
        raise HTTPException(status_code=404, detail="MCP server not found")
    return {"ok": True}


@router.post("/servers/{server_id}/connect")
async def connect_server(server_id: str) -> dict[str, Any]:
    try:
        srv = await mcp_manager.connect(server_id)
        return {"ok": srv.get("connected", False), "server": srv}
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.post("/servers/{server_id}/disconnect")
async def disconnect_server(server_id: str) -> dict[str, Any]:
    try:
        srv = await mcp_manager.disconnect(server_id)
        return {"ok": True, "server": srv}
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.get("/tools")
async def list_all_tools() -> dict[str, Any]:
    tools = mcp_manager.list_all_tools()
    return {"tools": tools, "count": len(tools)}


@router.post("/servers/{server_id}/tools/call")
async def call_server_tool(server_id: str, body: McpToolCallSchema) -> dict[str, Any]:
    return await mcp_manager.call_tool(server_id, body.tool_name, body.arguments)


@router.get("/servers/{server_id}/resources/read")
async def read_server_resource(server_id: str, uri: str) -> dict[str, Any]:
    return await mcp_manager.read_resource(server_id, uri)


@router.get("/topology")
async def get_mcp_topology() -> dict[str, Any]:
    servers = mcp_manager.list_servers()
    tools = mcp_manager.list_all_tools()
    return {
        "client": "AgentFlow FastMCP Client Bus",
        "servers": servers,
        "tools": tools,
        "connected_count": sum(1 for s in servers if s["connected"]),
        "total_tools": len(tools),
    }
