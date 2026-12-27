"""FastAPI routes for Workflow CRUD, templates, validation, and node catalog."""

from __future__ import annotations

import json
import uuid
from typing import Any

from fastapi import APIRouter, HTTPException
from sqlalchemy import select

from backend.app.config import WORKFLOWS_DIR
from backend.app.database.models import WorkflowRecord
from backend.app.database.session import AsyncSessionLocal
from backend.app.nodes.catalog import NODE_CATALOG
from backend.app.runtime.engine import workflow_engine
from backend.app.runtime.templates import STARTER_TEMPLATES
from backend.app.schemas.workflow import WorkflowDefinition

router = APIRouter(prefix="/api", tags=["workflows"])


async def seed_starter_workflows() -> None:
    async with AsyncSessionLocal() as session:
        existing = (await session.execute(select(WorkflowRecord))).scalars().all()
        if existing:
            return
        for tpl in STARTER_TEMPLATES:
            wf_def = WorkflowDefinition(**tpl)
            session.add(
                WorkflowRecord(
                    id=wf_def.workflow_id,
                    name=wf_def.name,
                    description=wf_def.description,
                    definition_json=wf_def.model_dump_json(),
                    version=1,
                    is_favorite=(wf_def.workflow_id == "tpl_mcp_desktop"),
                    tags_json=json.dumps(wf_def.tags),
                )
            )
            (WORKFLOWS_DIR / f"{wf_def.workflow_id}.json").write_text(wf_def.model_dump_json(indent=2), encoding="utf-8")
        await session.commit()


@router.get("/nodes/catalog")
async def get_node_catalog() -> dict[str, Any]:
    return {"nodes": NODE_CATALOG, "count": len(NODE_CATALOG)}


@router.get("/workflows/templates")
async def get_templates() -> dict[str, Any]:
    return {"templates": STARTER_TEMPLATES}


@router.get("/workflows")
async def list_workflows() -> dict[str, Any]:
    async with AsyncSessionLocal() as session:
        rows = (await session.execute(select(WorkflowRecord).order_by(WorkflowRecord.updated_at.desc()))).scalars().all()
    items = []
    for r in rows:
        defn = json.loads(r.definition_json)
        items.append(
            {
                "workflow_id": r.id,
                "name": r.name,
                "description": r.description,
                "version": r.version,
                "is_favorite": r.is_favorite,
                "tags": json.loads(r.tags_json or "[]"),
                "node_count": len(defn.get("nodes", [])),
                "edge_count": len(defn.get("edges", [])),
                "updated_at": r.updated_at.isoformat() if r.updated_at else "",
                "definition": defn,
            }
        )
    return {"workflows": items}


@router.get("/workflows/{workflow_id}")
async def get_workflow(workflow_id: str) -> dict[str, Any]:
    async with AsyncSessionLocal() as session:
        rec = await session.get(WorkflowRecord, workflow_id)
        if not rec:
            raise HTTPException(status_code=404, detail="Workflow not found")
        return json.loads(rec.definition_json)


@router.post("/workflows")
async def save_workflow(workflow: WorkflowDefinition) -> dict[str, Any]:
    wf_id = workflow.workflow_id or f"wf_{uuid.uuid4().hex[:8]}"
    workflow.workflow_id = wf_id
    async with AsyncSessionLocal() as session:
        existing = await session.get(WorkflowRecord, wf_id)
        if existing:
            existing.name = workflow.name
            existing.description = workflow.description
            existing.version += 1
            workflow.version = existing.version
            existing.is_favorite = workflow.is_favorite
            existing.tags_json = json.dumps(workflow.tags)
            existing.definition_json = workflow.model_dump_json()
        else:
            session.add(
                WorkflowRecord(
                    id=wf_id,
                    name=workflow.name,
                    description=workflow.description,
                    definition_json=workflow.model_dump_json(),
                    version=workflow.version,
                    is_favorite=workflow.is_favorite,
                    tags_json=json.dumps(workflow.tags),
                )
            )
        await session.commit()
    (WORKFLOWS_DIR / f"{wf_id}.json").write_text(workflow.model_dump_json(indent=2), encoding="utf-8")
    return {"ok": True, "workflow": workflow.model_dump()}


@router.post("/workflows/{workflow_id}/favorite")
async def toggle_favorite(workflow_id: str) -> dict[str, Any]:
    async with AsyncSessionLocal() as session:
        rec = await session.get(WorkflowRecord, workflow_id)
        if not rec:
            raise HTTPException(status_code=404, detail="Workflow not found")
        rec.is_favorite = not rec.is_favorite
        defn = json.loads(rec.definition_json)
        defn["is_favorite"] = rec.is_favorite
        rec.definition_json = json.dumps(defn)
        await session.commit()
        return {"ok": True, "workflow_id": workflow_id, "is_favorite": rec.is_favorite}


@router.delete("/workflows/{workflow_id}")
async def delete_workflow(workflow_id: str) -> dict[str, Any]:
    async with AsyncSessionLocal() as session:
        rec = await session.get(WorkflowRecord, workflow_id)
        if not rec:
            raise HTTPException(status_code=404, detail="Workflow not found")
        await session.delete(rec)
        await session.commit()
    json_file = WORKFLOWS_DIR / f"{workflow_id}.json"
    if json_file.exists():
        json_file.unlink()
    return {"ok": True}


@router.post("/workflows/validate")
async def validate_workflow(workflow: WorkflowDefinition) -> dict[str, Any]:
    return workflow_engine.validate_workflow(workflow)
