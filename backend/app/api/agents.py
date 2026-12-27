"""FastAPI routes for Agent Registry CRUD and direct agent test execution."""

from __future__ import annotations

import json
import time
import uuid
from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from sqlalchemy import select

from backend.app.database.models import AgentRecord
from backend.app.database.session import AsyncSessionLocal
from backend.app.llm.providers import generate_llm_response
from backend.app.mcp.manager import mcp_manager
from backend.app.schemas.workflow import AgentDefinitionSchema

router = APIRouter(prefix="/api/agents", tags=["agents"])


async def seed_default_agents() -> None:
    async with AsyncSessionLocal() as session:
        existing = (await session.execute(select(AgentRecord))).scalars().all()
        if existing:
            return
        defaults = [
            AgentDefinitionSchema(
                agent_id="agent_orchestrator",
                name="AVALON-CORE // Orchestrator",
                role="Supervisor & Mission Coordinator",
                description="Coordinates specialized agents and MCP tool pipelines.",
                provider="gemini",
                model="gemini-2.5-flash",
                system_prompt="You are AVALON-CORE, an autonomous mission orchestrator. Verify facts before reporting.",
                mcp_servers=["workspace-tools"],
                tools=["get_host_telemetry", "list_workspace_files"],
            ),
            AgentDefinitionSchema(
                agent_id="agent_researcher",
                name="VECTOR-7 // Research Analyst",
                role="Deep Workspace & API Researcher",
                description="Inspects files, APIs, and memory stores to synthesize briefings.",
                provider="gemini",
                model="gemini-2.5-flash",
                system_prompt="Investigate carefully using workspace and HTTP tools. Cite exact file paths and metrics.",
                mcp_servers=["workspace-tools"],
                tools=["list_workspace_files", "read_workspace_file", "fetch_http_json"],
            ),
            AgentDefinitionSchema(
                agent_id="agent_desktop",
                name="NEXUS-OPS // Workstation Pilot",
                role="Windows Host Automation Agent",
                description="Executes workstation telemetry, window management, and PowerShell via NEXUS FastMCP.",
                provider="gemini",
                model="gemini-2.5-flash",
                system_prompt="Operate NEXUS-OS tools safely. Confirm destructive actions before proceeding.",
                mcp_servers=["nexus-scifi-controller", "workspace-tools"],
                tools=["get_dashboard_state", "list_running_processes", "list_open_windows"],
            ),
        ]
        for a in defaults:
            session.add(
                AgentRecord(
                    id=a.agent_id or f"agent_{uuid.uuid4().hex[:8]}",
                    name=a.name,
                    role=a.role,
                    description=a.description,
                    provider=a.provider,
                    model=a.model,
                    system_prompt=a.system_prompt,
                    config_json=a.model_dump_json(),
                    status="READY",
                )
            )
        await session.commit()


@router.get("")
async def list_agents() -> dict[str, Any]:
    async with AsyncSessionLocal() as session:
        rows = (await session.execute(select(AgentRecord).order_by(AgentRecord.updated_at.desc()))).scalars().all()
    agents = []
    for r in rows:
        cfg = json.loads(r.config_json or "{}")
        agents.append(
            {
                "agent_id": r.id,
                "name": r.name,
                "role": r.role,
                "description": r.description,
                "provider": r.provider,
                "model": r.model,
                "system_prompt": r.system_prompt,
                "status": r.status,
                "total_runs": r.total_runs,
                "avg_duration_ms": r.avg_duration_ms,
                **{k: v for k, v in cfg.items() if k not in ("agent_id", "name", "role", "description", "provider", "model", "system_prompt")},
            }
        )
    return {"agents": agents}


@router.post("")
async def upsert_agent(body: AgentDefinitionSchema) -> dict[str, Any]:
    aid = body.agent_id or f"agent_{uuid.uuid4().hex[:8]}"
    body.agent_id = aid
    async with AsyncSessionLocal() as session:
        existing = await session.get(AgentRecord, aid)
        if existing:
            existing.name = body.name
            existing.role = body.role
            existing.description = body.description
            existing.provider = body.provider
            existing.model = body.model
            existing.system_prompt = body.system_prompt
            existing.config_json = body.model_dump_json()
        else:
            session.add(
                AgentRecord(
                    id=aid,
                    name=body.name,
                    role=body.role,
                    description=body.description,
                    provider=body.provider,
                    model=body.model,
                    system_prompt=body.system_prompt,
                    config_json=body.model_dump_json(),
                    status="READY",
                )
            )
        await session.commit()
    return {"ok": True, "agent": body.model_dump()}


@router.delete("/{agent_id}")
async def delete_agent(agent_id: str) -> dict[str, Any]:
    async with AsyncSessionLocal() as session:
        rec = await session.get(AgentRecord, agent_id)
        if not rec:
            raise HTTPException(status_code=404, detail="Agent not found")
        await session.delete(rec)
        await session.commit()
    return {"ok": True}


class AgentTestPayload(BaseModel):
    prompt: str


@router.post("/{agent_id}/test")
async def test_agent(agent_id: str, body: AgentTestPayload) -> dict[str, Any]:
    async with AsyncSessionLocal() as session:
        rec = await session.get(AgentRecord, agent_id)
        if not rec:
            raise HTTPException(status_code=404, detail="Agent not found")
        cfg = json.loads(rec.config_json or "{}")

    t0 = time.perf_counter()
    tools = []
    tool_to_srv = {}
    for sid in cfg.get("mcp_servers", []):
        srv = mcp_manager.get_server(sid)
        if srv and srv.connected:
            for t in srv.tools:
                tools.append(t)
                tool_to_srv[t["name"]] = sid

    messages: list[dict[str, Any]] = [{"role": "user", "content": body.prompt}]
    actions: list[dict[str, Any]] = []
    final_text = ""
    total_tokens = 0

    for _ in range(int(cfg.get("max_iterations", 4))):
        resp = await generate_llm_response(
            provider=rec.provider,
            model=rec.model,
            messages=messages,
            system_prompt=rec.system_prompt,
            temperature=float(cfg.get("temperature", 0.3)),
            max_tokens=int(cfg.get("max_tokens", 1024)),
            tools=tools or None,
        )
        if not resp.get("ok"):
            return {"ok": False, "error": resp.get("error")}
        total_tokens += int(resp.get("tokens", 0))
        final_text = resp.get("text") or final_text
        tcalls = resp.get("tool_calls") or []
        if not tcalls:
            break
        messages.append({"role": "assistant", "content": resp.get("text", ""), "tool_calls": tcalls})
        for tc in tcalls:
            sid = tool_to_srv.get(tc["name"])
            res = await mcp_manager.call_tool(sid, tc["name"], tc.get("arguments") or {}) if sid else {"ok": False, "error": "Tool server disconnected"}
            actions.append({"tool": tc["name"], "arguments": tc.get("arguments"), "result": res})
            messages.append({"role": "user", "tool_response": {"name": tc["name"], "output": res}})

    dur = round((time.perf_counter() - t0) * 1000.0, 2)
    async with AsyncSessionLocal() as session:
        rec = await session.get(AgentRecord, agent_id)
        if rec:
            n = rec.total_runs + 1
            rec.avg_duration_ms = round(((rec.avg_duration_ms * rec.total_runs) + dur) / n, 2)
            rec.total_runs = n
            await session.commit()

    return {"ok": True, "text": final_text, "actions": actions, "tokens": total_tokens, "duration_ms": dur}
