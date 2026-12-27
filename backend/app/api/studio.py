"""FastAPI routes for Prompt Lab, Memory Manager, Python Components, Credentials, and System Telemetry."""

from __future__ import annotations

import json
import os
import platform
import shutil
import subprocess
import uuid
from typing import Any

import psutil
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from sqlalchemy import func, select

from backend.app.config import RuntimeSafetySettings
from backend.app.database.models import (
    AgentRecord,
    ExecutionRecord,
    PromptTemplateRecord,
    PromptVersionRecord,
    PythonComponentRecord,
    WorkflowRecord,
)
from backend.app.database.session import AsyncSessionLocal
from backend.app.llm.providers import AVAILABLE_PROVIDERS, discover_ollama_models, generate_llm_response
from backend.app.mcp.manager import mcp_manager
from backend.app.memory.store import memory_store
from backend.app.runtime.engine import workflow_engine
from backend.app.schemas.workflow import (
    CredentialUpsertSchema,
    PromptTestSchema,
    PythonComponentSchema,
)
from backend.app.security.python_sandbox import execute_restricted_python
from backend.app.security.vault import vault

router = APIRouter(prefix="/api", tags=["studio"])


# --- Prompts Laboratory ---
@router.get("/prompts")
async def list_prompts() -> dict[str, Any]:
    async with AsyncSessionLocal() as session:
        rows = (await session.execute(select(PromptTemplateRecord).order_by(PromptTemplateRecord.updated_at.desc()))).scalars().all()
        versions = (await session.execute(select(PromptVersionRecord).order_by(PromptVersionRecord.created_at.desc()).limit(50))).scalars().all()
    return {
        "prompts": [
            {
                "id": p.id,
                "name": p.name,
                "system_prompt": p.system_prompt,
                "user_prompt": p.user_prompt,
                "provider": p.provider,
                "model": p.model,
                "temperature": p.temperature,
                "max_tokens": p.max_tokens,
                "version": p.version,
            }
            for p in rows
        ],
        "versions": [
            {
                "id": v.id,
                "prompt_id": v.prompt_id,
                "version": v.version,
                "system_prompt": v.system_prompt,
                "user_prompt": v.user_prompt,
                "variables": json.loads(v.variables_json or "{}"),
                "output_text": v.output_text,
                "created_at": v.created_at.isoformat() if v.created_at else "",
            }
            for v in versions
        ],
    }


@router.post("/prompts/test")
async def test_prompt(body: PromptTestSchema) -> dict[str, Any]:
    rendered_sys = body.system_prompt
    rendered_user = body.user_prompt
    for k, v in body.variables.items():
        token = f"{{{{{k}}}}}"
        rendered_sys = rendered_sys.replace(token, str(v))
        rendered_user = rendered_user.replace(token, str(v))

    resp = await generate_llm_response(
        provider=body.provider,
        model=body.model,
        messages=[{"role": "user", "content": rendered_user}],
        system_prompt=rendered_sys,
        temperature=body.temperature,
        max_tokens=body.max_tokens,
    )

    if body.save_version:
        pid = body.name.lower().replace(" ", "_")
        async with AsyncSessionLocal() as session:
            tpl = await session.get(PromptTemplateRecord, pid)
            if tpl:
                tpl.version += 1
                tpl.system_prompt = body.system_prompt
                tpl.user_prompt = body.user_prompt
                tpl.provider = body.provider
                tpl.model = body.model
                tpl.temperature = body.temperature
                tpl.max_tokens = body.max_tokens
                ver_num = tpl.version
            else:
                ver_num = 1
                session.add(
                    PromptTemplateRecord(
                        id=pid,
                        name=body.name,
                        system_prompt=body.system_prompt,
                        user_prompt=body.user_prompt,
                        provider=body.provider,
                        model=body.model,
                        temperature=body.temperature,
                        max_tokens=body.max_tokens,
                        version=1,
                    )
                )
            session.add(
                PromptVersionRecord(
                    id=f"pv_{uuid.uuid4().hex[:10]}",
                    prompt_id=pid,
                    version=ver_num,
                    system_prompt=rendered_sys,
                    user_prompt=rendered_user,
                    variables_json=json.dumps(body.variables),
                    output_text=resp.get("text") or resp.get("error", ""),
                )
            )
            await session.commit()

    return {**resp, "rendered_system": rendered_sys, "rendered_user": rendered_user}


# --- Memory Manager ---
class MemoryWriteRequest(BaseModel):
    namespace: str = "default"
    memory_type: str = "short_term"
    key: str = ""
    content: str
    metadata: dict[str, Any] = {}


@router.get("/memory")
async def list_memory(namespace: str | None = None, memory_type: str | None = None, limit: int = 50) -> dict[str, Any]:
    entries = await memory_store.list_entries(namespace=namespace, memory_type=memory_type, limit=limit)
    return {"entries": entries}


@router.get("/memory/search")
async def search_memory(query: str, namespace: str | None = None, top_k: int = 5) -> dict[str, Any]:
    matches = await memory_store.search(query, namespace=namespace, top_k=top_k)
    return {"matches": matches}


@router.post("/memory")
async def write_memory(body: MemoryWriteRequest) -> dict[str, Any]:
    entry = await memory_store.write(
        namespace=body.namespace,
        memory_type=body.memory_type,
        key=body.key,
        content=body.content,
        metadata=body.metadata,
    )
    return {"ok": True, "entry": entry}


@router.delete("/memory")
async def clear_memory(namespace: str | None = None) -> dict[str, Any]:
    removed = await memory_store.clear(namespace=namespace)
    return {"ok": True, "removed": removed}


# --- Python Components ---
@router.get("/components")
async def list_components() -> dict[str, Any]:
    async with AsyncSessionLocal() as session:
        rows = (await session.execute(select(PythonComponentRecord).order_by(PythonComponentRecord.updated_at.desc()))).scalars().all()
    return {
        "components": [
            {
                "component_id": c.id,
                "name": c.name,
                "description": c.description,
                "code": c.code,
                "input_schema": json.loads(c.input_schema_json or "{}"),
            }
            for c in rows
        ]
    }


@router.post("/components")
async def save_component(body: PythonComponentSchema) -> dict[str, Any]:
    cid = body.component_id or f"py_{uuid.uuid4().hex[:8]}"
    async with AsyncSessionLocal() as session:
        existing = await session.get(PythonComponentRecord, cid)
        if existing:
            existing.name = body.name
            existing.description = body.description
            existing.code = body.code
            existing.input_schema_json = json.dumps(body.input_schema)
        else:
            session.add(
                PythonComponentRecord(
                    id=cid,
                    name=body.name,
                    description=body.description,
                    code=body.code,
                    input_schema_json=json.dumps(body.input_schema),
                )
            )
        await session.commit()
    return {"ok": True, "component_id": cid}


class PythonTestPayload(BaseModel):
    code: str
    inputs: dict[str, Any] = {}


@router.post("/components/test")
async def test_python_component(body: PythonTestPayload) -> dict[str, Any]:
    return await execute_restricted_python(body.code, inputs=body.inputs, timeout_sec=workflow_engine.safety.python_timeout_sec)


# --- Credentials & Models ---
@router.get("/credentials")
async def list_credentials() -> dict[str, Any]:
    return {"credentials": await vault.list_masked()}


@router.post("/credentials")
async def upsert_credential(body: CredentialUpsertSchema) -> dict[str, Any]:
    if not body.value.strip():
        raise HTTPException(status_code=400, detail="Credential value cannot be empty")
    await vault.upsert(body.provider, body.key_name, body.value)
    return {"ok": True, "key_name": body.key_name.upper()}


@router.delete("/credentials/{key_name}")
async def delete_credential(key_name: str) -> dict[str, Any]:
    ok = await vault.delete(key_name)
    return {"ok": ok}


@router.get("/models/providers")
async def get_providers() -> dict[str, Any]:
    ollama = await discover_ollama_models(workflow_engine.safety.ollama_base_url)
    return {"providers": AVAILABLE_PROVIDERS, "ollama": ollama}


# --- System Telemetry & Settings ---
def _query_gpu() -> dict[str, Any] | None:
    if not shutil.which("nvidia-smi"):
        return None
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=name,utilization.gpu,memory.used,memory.total", "--format=csv,noheader,nounits"],
            text=True,
            timeout=2,
        ).strip()
        if not out:
            return None
        parts = [p.strip() for p in out.splitlines()[0].split(",")]
        return {
            "name": parts[0],
            "util_percent": float(parts[1]),
            "vram_used_mb": float(parts[2]),
            "vram_total_mb": float(parts[3]),
        }
    except Exception:
        return None


@router.get("/system/telemetry")
async def get_system_telemetry() -> dict[str, Any]:
    cpu_pct = psutil.cpu_percent(interval=None)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage(os.path.splitdrive(os.getcwd())[0] + "\\")
    gpu = _query_gpu()

    async with AsyncSessionLocal() as session:
        total_agents = (await session.execute(select(func.count(AgentRecord.id)))).scalar() or 0
        total_workflows = (await session.execute(select(func.count(WorkflowRecord.id)))).scalar() or 0
        execs = (await session.execute(select(ExecutionRecord))).scalars().all()

    completed = [e for e in execs if e.status == "COMPLETED"]
    failed = [e for e in execs if e.status == "FAILED"]
    avg_ms = round(sum(e.duration_ms for e in completed) / len(completed), 1) if completed else 0.0
    total_tokens = sum(e.total_tokens for e in execs)

    servers = mcp_manager.list_servers()
    tools = mcp_manager.list_all_tools()

    return {
        "system": {
            "hostname": platform.node(),
            "os": f"{platform.system()} {platform.release()}",
            "cpu_percent": round(cpu_pct, 1),
            "ram_percent": round(mem.percent, 1),
            "ram_used_gb": round(mem.used / (1024**3), 2),
            "ram_total_gb": round(mem.total / (1024**3), 2),
            "disk_percent": round(disk.percent, 1),
            "gpu": gpu,
        },
        "orchestration": {
            "total_agents": total_agents,
            "active_agents": len(workflow_engine.active),
            "total_workflows": total_workflows,
            "active_workflows": len(workflow_engine.active),
            "registered_mcp_servers": len(servers),
            "connected_mcp_servers": sum(1 for s in servers if s["connected"]),
            "available_tools": len(tools),
            "completed_executions": len(completed),
            "failed_executions": len(failed),
            "avg_execution_ms": avg_ms,
            "total_tokens": total_tokens,
        },
    }


@router.get("/settings/runtime")
async def get_runtime_settings() -> dict[str, Any]:
    return workflow_engine.safety.model_dump()


@router.post("/settings/runtime")
async def update_runtime_settings(body: RuntimeSafetySettings) -> dict[str, Any]:
    workflow_engine.safety = body
    return {"ok": True, "settings": body.model_dump()}
