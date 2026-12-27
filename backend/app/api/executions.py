"""FastAPI routes for Workflow Execution control, live state, approvals, and execution history."""

from __future__ import annotations

import json
from typing import Any

from fastapi import APIRouter, HTTPException
from sqlalchemy import select

from backend.app.database.models import ExecutionRecord, NodeExecutionRecord, WorkflowRecord
from backend.app.database.session import AsyncSessionLocal
from backend.app.events.bus import event_bus
from backend.app.runtime.engine import workflow_engine
from backend.app.schemas.workflow import (
    ApprovalDecisionRequest,
    ExecutionStartRequest,
    WorkflowDefinition,
)

router = APIRouter(prefix="/api/executions", tags=["executions"])


@router.post("/start")
async def start_execution(req: ExecutionStartRequest) -> dict[str, Any]:
    wf: WorkflowDefinition | None = req.workflow
    if wf is None and req.workflow_id:
        async with AsyncSessionLocal() as session:
            rec = await session.get(WorkflowRecord, req.workflow_id)
            if not rec:
                raise HTTPException(status_code=404, detail="Workflow not found")
            wf = WorkflowDefinition(**json.loads(rec.definition_json))
    if wf is None:
        raise HTTPException(status_code=400, detail="Provide either workflow_id or workflow definition.")
    try:
        return await workflow_engine.start_execution(
            wf,
            inputs=req.inputs,
            debug_mode=req.debug_mode,
            max_duration_sec=req.max_duration_sec,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/{execution_id}/pause")
async def pause_execution(execution_id: str) -> dict[str, Any]:
    return await workflow_engine.pause(execution_id)


@router.post("/{execution_id}/resume")
async def resume_execution(execution_id: str) -> dict[str, Any]:
    return await workflow_engine.resume(execution_id)


@router.post("/{execution_id}/step")
async def step_execution(execution_id: str) -> dict[str, Any]:
    return await workflow_engine.step(execution_id)


@router.post("/{execution_id}/cancel")
async def cancel_execution(execution_id: str) -> dict[str, Any]:
    return await workflow_engine.cancel(execution_id)


@router.post("/{execution_id}/approve")
async def approve_node(execution_id: str, req: ApprovalDecisionRequest) -> dict[str, Any]:
    return await workflow_engine.resolve_approval(execution_id, req.node_id, req.approved, req.comment)


@router.get("")
async def list_executions(limit: int = 50) -> dict[str, Any]:
    async with AsyncSessionLocal() as session:
        rows = (
            await session.execute(select(ExecutionRecord).order_by(ExecutionRecord.started_at.desc()).limit(limit))
        ).scalars().all()
    return {
        "executions": [
            {
                "execution_id": r.id,
                "workflow_id": r.workflow_id,
                "workflow_name": r.workflow_name,
                "status": r.status,
                "duration_ms": r.duration_ms,
                "total_tokens": r.total_tokens,
                "error_message": r.error_message,
                "started_at": r.started_at.isoformat() if r.started_at else "",
                "completed_at": r.completed_at.isoformat() if r.completed_at else "",
            }
            for r in rows
        ]
    }


@router.get("/events/recent")
async def recent_events(limit: int = 120) -> dict[str, Any]:
    return {"events": event_bus.recent(limit)}


@router.get("/{execution_id}")
async def get_execution_detail(execution_id: str) -> dict[str, Any]:
    async with AsyncSessionLocal() as session:
        rec = await session.get(ExecutionRecord, execution_id)
        if not rec:
            raise HTTPException(status_code=404, detail="Execution not found")
        node_rows = (
            await session.execute(
                select(NodeExecutionRecord)
                .where(NodeExecutionRecord.execution_id == execution_id)
                .order_by(NodeExecutionRecord.started_at.asc())
            )
        ).scalars().all()
    return {
        "execution_id": rec.id,
        "workflow_id": rec.workflow_id,
        "workflow_name": rec.workflow_name,
        "status": rec.status,
        "inputs": json.loads(rec.inputs_json or "{}"),
        "outputs": json.loads(rec.outputs_json or "{}"),
        "error_message": rec.error_message,
        "duration_ms": rec.duration_ms,
        "total_tokens": rec.total_tokens,
        "started_at": rec.started_at.isoformat() if rec.started_at else "",
        "completed_at": rec.completed_at.isoformat() if rec.completed_at else "",
        "nodes": [
            {
                "node_id": n.node_id,
                "node_type": n.node_type,
                "status": n.status,
                "input": json.loads(n.input_json or "{}"),
                "output": json.loads(n.output_json or "{}"),
                "error_message": n.error_message,
                "duration_ms": n.duration_ms,
                "tokens_used": n.tokens_used,
                "started_at": n.started_at.isoformat() if n.started_at else "",
                "completed_at": n.completed_at.isoformat() if n.completed_at else "",
            }
            for n in node_rows
        ],
    }
