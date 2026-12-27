"""FastAPI routes for ARCHON live MCP visualization and natural-language orchestration."""

from __future__ import annotations

import uuid
from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel

from backend.app.events.bus import event_bus
from backend.app.mcp.manager import mcp_manager
from backend.app.runtime.engine import workflow_engine
from backend.app.schemas.workflow import WorkflowDefinition

router = APIRouter(prefix="/api/archon", tags=["archon"])


class ArchonMcpEvent(BaseModel):
    source: str = "nexus-scifi-controller"
    stage: str = "started"  # "started" | "completed" | "failed"
    tool_name: str
    params: dict[str, Any] = {}
    result: Any = None
    duration_ms: float = 0.0
    error: str = ""


class ArchonAskRequest(BaseModel):
    prompt: str
    provider: str | None = None
    model: str | None = None


@router.post("/mcp-event")
async def ingest_mcp_event(evt: ArchonMcpEvent) -> dict[str, Any]:
    """Broadcast real-time MCP tool activity from NEXUS-OS to all AgentFlow WebSocket clients."""
    event_type = (
        "tool_call_started"
        if evt.stage == "started"
        else ("execution_error" if evt.stage == "failed" else "tool_call_completed")
    )
    await event_bus.emit(
        event_type,
        workflow_id="archon_live",
        execution_id="mcp_live",
        node_id=f"tool:{evt.tool_name}",
        payload={
            "source": evt.source,
            "stage": evt.stage,
            "tool_name": evt.tool_name,
            "arguments": evt.params,
            "output": evt.result,
            "duration_ms": evt.duration_ms,
            "error": evt.error,
            "ok": evt.stage != "failed",
        },
    )
    await event_bus.emit(
        "archon_activity",
        workflow_id="archon_live",
        execution_id="mcp_live",
        node_id=evt.tool_name,
        payload=evt.model_dump(),
    )
    return {"ok": True}


@router.post("/ask")
async def ask_archon(req: ArchonAskRequest) -> dict[str, Any]:
    """Build and execute a live ARCHON desktop-agent workflow connected to NEXUS & workspace MCP tools."""
    nexus_srv = mcp_manager.get_server("nexus-http-bus")
    if nexus_srv and not nexus_srv.connected:
        await mcp_manager.connect("nexus-http-bus")

    connected_ids = [s["server_id"] for s in mcp_manager.list_servers() if s["connected"]]
    if not connected_ids:
        connected_ids = ["workspace-tools"]

    provider = req.provider or workflow_engine.safety.default_llm_provider
    model = req.model or workflow_engine.safety.default_llm_model

    wf_id = f"archon_{uuid.uuid4().hex[:6]}"
    wf = WorkflowDefinition(
        workflow_id=wf_id,
        name=f"ARCHON // {req.prompt[:38]}",
        description="Live ARCHON autonomous desktop & MCP execution pipeline",
        nodes=[
            {
                "id": "archon_in",
                "type": "user_input",
                "label": "Operator Directive",
                "category": "io",
                "position": {"x": 80, "y": 170},
                "config": {"text": req.prompt},
            },
            {
                "id": "archon_core",
                "type": "desktop_agent",
                "label": "ARCHON Orchestrator",
                "category": "agent",
                "position": {"x": 410, "y": 170},
                "config": {
                    "provider": provider,
                    "model": model,
                    "system_prompt": (
                        "You are ARCHON, an autonomous futuristic workstation AI integrated with NEXUS-OS and AgentFlow Studio. "
                        "Use the attached FastMCP tools to inspect or control the user's computer accurately and report concise results."
                    ),
                    "mcp_servers": connected_ids,
                    "max_iterations": 6,
                    "memory_namespace": "archon",
                },
            },
            {
                "id": "archon_out",
                "type": "text_output",
                "label": "ARCHON Response",
                "category": "io",
                "position": {"x": 760, "y": 170},
                "config": {},
            },
        ],
        edges=[
            {"id": "a_e1", "source": "archon_in", "target": "archon_core"},
            {"id": "a_e2", "source": "archon_core", "target": "archon_out"},
        ],
    )
    started = await workflow_engine.start_execution(wf, inputs={"user_input": req.prompt})
    return {**started, "workflow": wf.model_dump()}


@router.post("/navigate")
async def navigate_frontend(section: str = "workflow_canvas") -> dict[str, Any]:
    """Ask the embedded AgentFlow Studio UI to switch section in real time."""
    await event_bus.emit(
        "ui_navigate",
        workflow_id="archon_live",
        payload={"section": section},
    )
    return {"ok": True, "section": section}
