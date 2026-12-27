"""Async Workflow Execution Engine with DAG scheduling, branching, loops, retries, HITL approval, and WebSocket events."""

from __future__ import annotations

import asyncio
import datetime
import json
import time
import uuid
from collections import defaultdict
from pathlib import Path
from typing import Any

import httpx

from backend.app.config import AGENTFLOW_DATA_DIR, ROOT_DIR, RuntimeSafetySettings
from backend.app.database.models import ExecutionRecord, NodeExecutionRecord
from backend.app.database.session import AsyncSessionLocal
from backend.app.events.bus import event_bus
from backend.app.llm.providers import generate_llm_response
from backend.app.mcp.manager import mcp_manager
from backend.app.memory.store import memory_store
from backend.app.schemas.workflow import (
    NodeExecutionState,
    WorkflowDefinition,
    WorkflowEdgeSchema,
    WorkflowNodeSchema,
)
from backend.app.security.python_sandbox import execute_restricted_python

SAFE_OUTPUT_DIR = AGENTFLOW_DATA_DIR / "outputs"
SAFE_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


class ActiveExecution:
    """Tracks live state, cancellation, pause, and human-approval futures for a workflow run."""

    def __init__(self, execution_id: str, workflow: WorkflowDefinition, debug_mode: bool = False) -> None:
        self.execution_id = execution_id
        self.workflow = workflow
        self.debug_mode = debug_mode
        self.status = "RUNNING"
        self.pause_event = asyncio.Event()
        self.pause_event.set()
        self.step_event = asyncio.Event()
        self.cancelled = False
        self.task: asyncio.Task | None = None
        self.approval_futures: dict[str, asyncio.Future] = {}
        self.node_states: dict[str, str] = {n.id: NodeExecutionState.IDLE.value for n in workflow.nodes}
        self.node_outputs: dict[str, Any] = {}
        self.total_tokens = 0


class WorkflowEngine:
    """Executes WorkflowDefinitions asynchronously with full telemetry and safety controls."""

    def __init__(self) -> None:
        self.active: dict[str, ActiveExecution] = {}
        self.safety = RuntimeSafetySettings()

    @staticmethod
    def validate_workflow(workflow: WorkflowDefinition) -> dict[str, Any]:
        errors: list[str] = []
        node_ids = {n.id for n in workflow.nodes}
        if not workflow.nodes:
            errors.append("Workflow has no nodes.")
        if len(node_ids) != len(workflow.nodes):
            errors.append("Duplicate node IDs detected.")
        for e in workflow.edges:
            if e.source not in node_ids:
                errors.append(f"Edge references missing source node '{e.source}'.")
            if e.target not in node_ids:
                errors.append(f"Edge references missing target node '{e.target}'.")

        # Cycle check (ignoring edges exiting a loop node back to an earlier node if explicitly marked)
        adj: dict[str, list[str]] = defaultdict(list)
        indeg: dict[str, int] = {nid: 0 for nid in node_ids}
        for e in workflow.edges:
            if e.source in node_ids and e.target in node_ids:
                adj[e.source].append(e.target)
                indeg[e.target] += 1
        q = [nid for nid, d in indeg.items() if d == 0]
        visited = 0
        while q:
            cur = q.pop(0)
            visited += 1
            for nxt in adj[cur]:
                indeg[nxt] -= 1
                if indeg[nxt] == 0:
                    q.append(nxt)
        if visited < len(node_ids):
            errors.append("Workflow graph contains a cycle. Use a 'loop' node's max_iterations instead of cyclic edges.")

        return {"valid": len(errors) == 0, "errors": errors, "node_count": len(workflow.nodes), "edge_count": len(workflow.edges)}

    async def start_execution(
        self,
        workflow: WorkflowDefinition,
        inputs: dict[str, Any] | None = None,
        debug_mode: bool = False,
        max_duration_sec: int | None = None,
    ) -> dict[str, Any]:
        validation = self.validate_workflow(workflow)
        if not validation["valid"]:
            raise ValueError("; ".join(validation["errors"]))

        execution_id = f"exec_{uuid.uuid4().hex[:12]}"
        ctx = ActiveExecution(execution_id, workflow, debug_mode=debug_mode)
        self.active[execution_id] = ctx

        async with AsyncSessionLocal() as session:
            session.add(
                ExecutionRecord(
                    id=execution_id,
                    workflow_id=workflow.workflow_id,
                    workflow_name=workflow.name,
                    status="RUNNING",
                    inputs_json=json.dumps(inputs or {}, default=str),
                )
            )
            await session.commit()

        timeout = max_duration_sec or self.safety.max_execution_duration_sec
        ctx.task = asyncio.create_task(self._run_workflow(ctx, inputs or {}, timeout))
        return {"execution_id": execution_id, "workflow_id": workflow.workflow_id, "status": "RUNNING"}

    async def pause(self, execution_id: str) -> dict[str, Any]:
        ctx = self.active.get(execution_id)
        if not ctx:
            return {"ok": False, "error": "Execution not active"}
        ctx.pause_event.clear()
        ctx.status = "PAUSED"
        await event_bus.emit("workflow_paused", workflow_id=ctx.workflow.workflow_id, execution_id=execution_id)
        return {"ok": True, "status": "PAUSED"}

    async def resume(self, execution_id: str) -> dict[str, Any]:
        ctx = self.active.get(execution_id)
        if not ctx:
            return {"ok": False, "error": "Execution not active"}
        ctx.pause_event.set()
        ctx.step_event.set()
        ctx.status = "RUNNING"
        await event_bus.emit("execution_log", workflow_id=ctx.workflow.workflow_id, execution_id=execution_id, payload={"level": "INFO", "message": "Execution resumed"})
        return {"ok": True, "status": "RUNNING"}

    async def step(self, execution_id: str) -> dict[str, Any]:
        ctx = self.active.get(execution_id)
        if not ctx:
            return {"ok": False, "error": "Execution not active"}
        ctx.step_event.set()
        return {"ok": True}

    async def cancel(self, execution_id: str) -> dict[str, Any]:
        ctx = self.active.get(execution_id)
        if not ctx:
            return {"ok": False, "error": "Execution not active"}
        ctx.cancelled = True
        ctx.pause_event.set()
        ctx.step_event.set()
        for fut in ctx.approval_futures.values():
            if not fut.done():
                fut.set_result({"approved": False, "comment": "Cancelled"})
        if ctx.task and not ctx.task.done():
            ctx.task.cancel()
        return {"ok": True, "status": "CANCELLED"}

    async def resolve_approval(self, execution_id: str, node_id: str, approved: bool, comment: str = "") -> dict[str, Any]:
        ctx = self.active.get(execution_id)
        if not ctx:
            return {"ok": False, "error": "Execution not active"}
        fut = ctx.approval_futures.get(node_id)
        if not fut or fut.done():
            return {"ok": False, "error": f"No pending approval for node '{node_id}'"}
        fut.set_result({"approved": approved, "comment": comment})
        await event_bus.emit(
            "approval_resolved",
            workflow_id=ctx.workflow.workflow_id,
            execution_id=execution_id,
            node_id=node_id,
            payload={"approved": approved, "comment": comment},
        )
        return {"ok": True, "approved": approved}

    async def _run_workflow(self, ctx: ActiveExecution, initial_inputs: dict[str, Any], timeout_sec: int) -> None:
        t0 = time.perf_counter()
        wf = ctx.workflow
        await event_bus.emit(
            "workflow_started",
            workflow_id=wf.workflow_id,
            execution_id=ctx.execution_id,
            payload={"workflow_name": wf.name, "node_count": len(wf.nodes), "debug_mode": ctx.debug_mode},
        )

        nodes_by_id = {n.id: n for n in wf.nodes}
        incoming: dict[str, list[WorkflowEdgeSchema]] = defaultdict(list)
        outgoing: dict[str, list[WorkflowEdgeSchema]] = defaultdict(list)
        for e in wf.edges:
            incoming[e.target].append(e)
            outgoing[e.source].append(e)

        # Track which incoming edges are active/deactivated by conditional routing
        edge_active: dict[str, bool | None] = {}
        for idx, e in enumerate(wf.edges):
            eid = e.id or f"{e.source}->{e.target}:{idx}"
            e.id = eid
            edge_active[eid] = None  # undecided

        final_status = "COMPLETED"
        error_msg = ""

        try:
            async def execute_graph() -> None:
                remaining = set(nodes_by_id.keys())
                while remaining:
                    if ctx.cancelled:
                        raise asyncio.CancelledError()
                    await ctx.pause_event.wait()

                    ready: list[WorkflowNodeSchema] = []
                    skipped: list[WorkflowNodeSchema] = []

                    for nid in list(remaining):
                        inc = incoming.get(nid, [])
                        if not inc:
                            ready.append(nodes_by_id[nid])
                            continue
                        # Wait until all predecessors finished (either COMPLETED/FAILED/SKIPPED)
                        preds_done = all(ctx.node_states[e.source] in ("COMPLETED", "FAILED", "CANCELLED", "SKIPPED") for e in inc)
                        if not preds_done:
                            continue
                        # If all incoming edges were explicitly deactivated (False), skip this node
                        has_active_edge = any(edge_active.get(e.id) is True for e in inc)
                        all_decided = all(edge_active.get(e.id) is not None for e in inc)
                        if all_decided and not has_active_edge:
                            skipped.append(nodes_by_id[nid])
                        elif any(edge_active.get(e.id) is True for e in inc):
                            ready.append(nodes_by_id[nid])
                        elif all(ctx.node_states[e.source] == "COMPLETED" for e in inc):
                            ready.append(nodes_by_id[nid])
                        else:
                            skipped.append(nodes_by_id[nid])

                    for s_node in skipped:
                        remaining.discard(s_node.id)
                        ctx.node_states[s_node.id] = "SKIPPED"
                        for out_e in outgoing.get(s_node.id, []):
                            edge_active[out_e.id] = False

                    if not ready:
                        if skipped:
                            continue
                        break

                    for r_node in ready:
                        remaining.discard(r_node.id)
                        ctx.node_states[r_node.id] = NodeExecutionState.QUEUED.value
                        await event_bus.emit(
                            "node_queued",
                            workflow_id=wf.workflow_id,
                            execution_id=ctx.execution_id,
                            node_id=r_node.id,
                            payload={"label": r_node.label or r_node.type, "type": r_node.type},
                        )

                    if ctx.debug_mode:
                        ctx.step_event.clear()
                        await event_bus.emit(
                            "execution_log",
                            workflow_id=wf.workflow_id,
                            execution_id=ctx.execution_id,
                            payload={"level": "DEBUG", "message": f"Debug pause before executing {[n.id for n in ready]}"},
                        )
                        await ctx.step_event.wait()

                    # Execute ready nodes concurrently (parallel execution!)
                    await asyncio.gather(
                        *(self._execute_single_node(ctx, n, incoming, outgoing, edge_active, initial_inputs) for n in ready)
                    )

            await asyncio.wait_for(execute_graph(), timeout=timeout_sec)

            if any(st == NodeExecutionState.FAILED.value for st in ctx.node_states.values()):
                final_status = "FAILED"
                error_msg = "One or more nodes failed during execution."

        except asyncio.CancelledError:
            final_status = "CANCELLED"
            error_msg = "Execution cancelled by operator."
            for nid, st in ctx.node_states.items():
                if st in ("QUEUED", "RUNNING", "WAITING", "PAUSED"):
                    ctx.node_states[nid] = NodeExecutionState.CANCELLED.value
            await event_bus.emit(
                "workflow_cancelled",
                workflow_id=wf.workflow_id,
                execution_id=ctx.execution_id,
                payload={"message": error_msg},
            )
        except asyncio.TimeoutError:
            final_status = "FAILED"
            error_msg = f"Workflow exceeded max duration ({timeout_sec}s)."
        except Exception as exc:
            final_status = "FAILED"
            error_msg = f"{type(exc).__name__}: {exc}"

        duration_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        ctx.status = final_status

        async with AsyncSessionLocal() as session:
            rec = await session.get(ExecutionRecord, ctx.execution_id)
            if rec:
                rec.status = final_status
                rec.outputs_json = json.dumps(ctx.node_outputs, default=str)
                rec.error_message = error_msg
                rec.duration_ms = duration_ms
                rec.total_tokens = ctx.total_tokens
                rec.completed_at = datetime.datetime.now(datetime.timezone.utc)
                await session.commit()

        evt_name = "workflow_completed" if final_status == "COMPLETED" else ("workflow_cancelled" if final_status == "CANCELLED" else "workflow_failed")
        await event_bus.emit(
            evt_name,
            workflow_id=wf.workflow_id,
            execution_id=ctx.execution_id,
            payload={
                "status": final_status,
                "duration_ms": duration_ms,
                "total_tokens": ctx.total_tokens,
                "error": error_msg,
                "outputs": ctx.node_outputs,
            },
        )
        # Keep brief record then drop active handle after 10s so status queries still see it
        await asyncio.sleep(10)
        self.active.pop(ctx.execution_id, None)

    async def _execute_single_node(
        self,
        ctx: ActiveExecution,
        node: WorkflowNodeSchema,
        incoming: dict[str, list[WorkflowEdgeSchema]],
        outgoing: dict[str, list[WorkflowEdgeSchema]],
        edge_active: dict[str, bool | None],
        initial_inputs: dict[str, Any],
    ) -> None:
        wf = ctx.workflow
        max_retries = int(node.config.get("max_retries", 0) or 0)
        retry_delay = float(node.config.get("retry_delay_sec", 1.0) or 1.0)

        # Gather upstream inputs
        inc_edges = incoming.get(node.id, [])
        upstream_map: dict[str, Any] = {}
        for e in inc_edges:
            if edge_active.get(e.id) is not False and e.source in ctx.node_outputs:
                upstream_map[e.source] = ctx.node_outputs[e.source]
        merged_input: Any
        if not upstream_map:
            merged_input = initial_inputs.get(node.id) or initial_inputs.get("input") or initial_inputs
        elif len(upstream_map) == 1:
            merged_input = next(iter(upstream_map.values()))
        else:
            merged_input = upstream_map

        t0 = time.perf_counter()
        started_at = datetime.datetime.now(datetime.timezone.utc)
        last_error = ""
        output: Any = None
        tokens_used = 0
        succeeded = False

        for attempt in range(max_retries + 1):
            if ctx.cancelled:
                return
            await ctx.pause_event.wait()

            if attempt > 0:
                ctx.node_states[node.id] = NodeExecutionState.RETRYING.value
                await event_bus.emit(
                    "node_retrying",
                    workflow_id=wf.workflow_id,
                    execution_id=ctx.execution_id,
                    node_id=node.id,
                    payload={"attempt": attempt, "max_retries": max_retries, "error": last_error},
                )
                await asyncio.sleep(retry_delay)

            ctx.node_states[node.id] = NodeExecutionState.RUNNING.value
            await event_bus.emit(
                "node_started",
                workflow_id=wf.workflow_id,
                execution_id=ctx.execution_id,
                node_id=node.id,
                payload={"label": node.label or node.type, "type": node.type, "input": merged_input},
            )

            try:
                res = await self._dispatch_node(ctx, node, merged_input, upstream_map, initial_inputs)
                output = res.get("output")
                tokens_used += int(res.get("tokens", 0) or 0)
                ctx.total_tokens += int(res.get("tokens", 0) or 0)
                if res.get("ok", True) is False:
                    raise RuntimeError(res.get("error", "Node execution failed"))
                succeeded = True
                break
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                last_error = f"{type(exc).__name__}: {exc}"

        duration_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        completed_at = datetime.datetime.now(datetime.timezone.utc)

        if succeeded:
            ctx.node_states[node.id] = NodeExecutionState.COMPLETED.value
            ctx.node_outputs[node.id] = output

            # Activate outgoing edges (respecting conditional handles if node returned route/branch)
            selected_branch = None
            if isinstance(output, dict) and "__branch__" in output:
                selected_branch = str(output["__branch__"])

            for out_e in outgoing.get(node.id, []):
                if selected_branch is not None and out_e.sourceHandle:
                    edge_active[out_e.id] = (out_e.sourceHandle == selected_branch)
                else:
                    edge_active[out_e.id] = True

            await event_bus.emit(
                "node_completed",
                workflow_id=wf.workflow_id,
                execution_id=ctx.execution_id,
                node_id=node.id,
                payload={
                    "label": node.label or node.type,
                    "type": node.type,
                    "duration_ms": duration_ms,
                    "tokens": tokens_used,
                    "output": output,
                    "active_edges": [e.id for e in outgoing.get(node.id, []) if edge_active.get(e.id) is True],
                },
            )
        else:
            ctx.node_states[node.id] = NodeExecutionState.FAILED.value
            for out_e in outgoing.get(node.id, []):
                edge_active[out_e.id] = False
            await event_bus.emit(
                "node_failed",
                workflow_id=wf.workflow_id,
                execution_id=ctx.execution_id,
                node_id=node.id,
                payload={"label": node.label or node.type, "type": node.type, "duration_ms": duration_ms, "error": last_error},
            )

        async with AsyncSessionLocal() as session:
            session.add(
                NodeExecutionRecord(
                    id=f"{ctx.execution_id}_{node.id}_{uuid.uuid4().hex[:6]}",
                    execution_id=ctx.execution_id,
                    node_id=node.id,
                    node_type=node.type,
                    status=ctx.node_states[node.id],
                    input_json=json.dumps(merged_input, default=str)[:8000],
                    output_json=json.dumps(output, default=str)[:8000],
                    error_message=last_error,
                    duration_ms=duration_ms,
                    tokens_used=tokens_used,
                    started_at=started_at,
                    completed_at=completed_at,
                )
            )
            await session.commit()

    @staticmethod
    def _as_text(val: Any) -> str:
        if val is None:
            return ""
        if isinstance(val, str):
            return val
        if isinstance(val, dict):
            for k in ("text", "output", "prompt", "result", "content", "summary"):
                if k in val and isinstance(val[k], str):
                    return val[k]
            return json.dumps(val, indent=2, default=str)
        return json.dumps(val, default=str)

    async def _dispatch_node(
        self,
        ctx: ActiveExecution,
        node: WorkflowNodeSchema,
        merged_input: Any,
        upstream_map: dict[str, Any],
        initial_inputs: dict[str, Any],
    ) -> dict[str, Any]:
        t = node.type
        cfg = node.config or {}
        wf_id = ctx.workflow.workflow_id
        ex_id = ctx.execution_id

        # --- Category 7: Input / Output ---
        if t in ("user_input", "text_input", "image_input", "file_input", "webhook_input"):
            val = initial_inputs.get(node.id) or initial_inputs.get("user_input") or cfg.get("text") or cfg.get("path") or cfg.get("sample_payload") or merged_input
            return {"ok": True, "output": val}

        if t in ("text_output", "json_output", "notification"):
            if t == "notification":
                await event_bus.emit(
                    "execution_log",
                    workflow_id=wf_id,
                    execution_id=ex_id,
                    node_id=node.id,
                    payload={"level": cfg.get("level", "INFO").upper(), "title": cfg.get("title", "Notification"), "message": self._as_text(merged_input)},
                )
            return {"ok": True, "output": merged_input}

        # --- Category 1: AI / LLM ---
        if t == "prompt_template":
            tpl = str(cfg.get("template", "{{input}}"))
            rendered = tpl.replace("{{input}}", self._as_text(merged_input)).replace("{{user_input}}", self._as_text(merged_input))
            if isinstance(merged_input, dict):
                for k, v in merged_input.items():
                    rendered = rendered.replace(f"{{{{{k}}}}}", self._as_text(v))
            return {"ok": True, "output": rendered}

        if t == "json_parser":
            raw = self._as_text(merged_input)
            cleaned = raw.strip()
            if cleaned.startswith("```"):
                lines = cleaned.splitlines()
                cleaned = "\n".join(lines[1:-1] if lines[-1].startswith("```") else lines[1:])
            parsed = json.loads(cleaned)
            path = str(cfg.get("extract_path", "")).strip()
            if path:
                for p in path.split("."):
                    parsed = parsed[p]
            return {"ok": True, "output": parsed}

        if t in ("llm_model", "gemini_model", "openai_model", "anthropic_model", "ollama_model", "structured_output"):
            default_prov = {"gemini_model": "gemini", "openai_model": "openai", "anthropic_model": "anthropic", "ollama_model": "ollama"}.get(t, cfg.get("provider", "gemini"))
            provider = str(cfg.get("provider") or default_prov)
            model = str(cfg.get("model") or "gemini-2.5-flash")
            prompt_text = self._as_text(merged_input) or str(cfg.get("prompt", "Hello"))
            resp = await generate_llm_response(
                provider=provider,
                model=model,
                messages=[{"role": "user", "content": prompt_text}],
                system_prompt=str(cfg.get("system_prompt", "")),
                temperature=float(cfg.get("temperature", 0.3)),
                max_tokens=int(cfg.get("max_tokens", 2048)),
                json_schema=cfg.get("schema") if t == "structured_output" else None,
                base_url=cfg.get("base_url"),
            )
            if not resp.get("ok"):
                return {"ok": False, "error": resp.get("error", "LLM call failed")}
            out: Any = resp["text"]
            if t == "structured_output":
                try:
                    out = json.loads(resp["text"])
                except Exception:
                    pass
            return {"ok": True, "output": out, "tokens": resp.get("tokens", 0)}

        # --- Category 2: Agent Nodes (ReAct Tool-Calling Loop) ---
        if t in ("ai_agent", "planner_agent", "research_agent", "coding_agent", "browser_agent", "desktop_agent", "supervisor_agent", "multi_agent_coordinator"):
            return await self._run_agent_node(ctx, node, merged_input)

        # --- Category 3: MCP Nodes ---
        if t == "mcp_server":
            srv_id = str(cfg.get("server_id", "workspace-tools"))
            srv = mcp_manager.get_server(srv_id)
            if srv and not srv.connected:
                info = await mcp_manager.connect(srv_id)
            elif srv:
                info = srv.to_dict()
            else:
                return {"ok": False, "error": f"MCP server '{srv_id}' not registered"}
            return {"ok": info.get("connected", False), "output": info, "error": info.get("last_error", "")}

        if t == "tool_discovery":
            srv_id = str(cfg.get("server_id", "workspace-tools"))
            info = await mcp_manager.connect(srv_id)
            return {"ok": info.get("connected", False), "output": info.get("tools", []), "error": info.get("last_error", "")}

        if t in ("mcp_tool", "tool_execution", "mcp_client"):
            srv_id = str(cfg.get("server_id", "workspace-tools"))
            tool_name = str(cfg.get("tool_name", "")).strip()
            args = dict(cfg.get("arguments") or {})
            if isinstance(merged_input, dict):
                if "tool_name" in merged_input and not tool_name:
                    tool_name = str(merged_input["tool_name"])
                if "arguments" in merged_input and isinstance(merged_input["arguments"], dict):
                    args = {**args, **merged_input["arguments"]}
            if not tool_name:
                return {"ok": False, "error": "No MCP tool_name configured"}
            res = await mcp_manager.call_tool(srv_id, tool_name, args, workflow_id=wf_id, execution_id=ex_id, node_id=node.id)
            return {"ok": res.get("ok", False), "output": res.get("output", res), "error": res.get("error", "")}

        if t == "mcp_resource":
            srv_id = str(cfg.get("server_id", "workspace-tools"))
            uri = str(cfg.get("uri", ""))
            res = await mcp_manager.read_resource(srv_id, uri)
            return {"ok": res.get("ok", False), "output": res.get("contents"), "error": res.get("error", "")}

        if t == "mcp_prompt":
            srv_id = str(cfg.get("server_id", "workspace-tools"))
            prompt_name = str(cfg.get("prompt_name", ""))
            res = await mcp_manager.get_prompt(srv_id, prompt_name, cfg.get("arguments") or {})
            return {"ok": res.get("ok", False), "output": res.get("messages"), "error": res.get("error", "")}

        # --- Category 4: Memory Nodes ---
        if t == "memory_writer":
            res = await memory_store.write(
                namespace=str(cfg.get("namespace", "default")),
                memory_type=str(cfg.get("memory_type", "long_term")),
                key=str(cfg.get("key", node.id)),
                content=self._as_text(merged_input),
                metadata={"workflow_id": wf_id, "execution_id": ex_id},
            )
            return {"ok": True, "output": res}

        if t in ("memory_retrieval", "vector_store", "long_term_memory", "short_term_memory", "conversation_memory"):
            ns = str(cfg.get("namespace", "default"))
            q = self._as_text(merged_input)
            if t in ("vector_store", "memory_retrieval") and q:
                items = await memory_store.search(q, namespace=ns, top_k=int(cfg.get("top_k", 5)))
            else:
                items = await memory_store.list_entries(namespace=ns, limit=int(cfg.get("limit", 10)))
            return {"ok": True, "output": items}

        # --- Category 5: Logic Nodes ---
        if t == "delay":
            secs = max(0.0, min(60.0, float(cfg.get("seconds", 1.0))))
            ctx.node_states[node.id] = NodeExecutionState.WAITING.value
            await event_bus.emit("node_waiting", workflow_id=wf_id, execution_id=ex_id, node_id=node.id, payload={"reason": f"Delay {secs}s"})
            await asyncio.sleep(secs)
            return {"ok": True, "output": merged_input}

        if t == "if_else":
            field = str(cfg.get("field", "")).strip()
            op = str(cfg.get("operator", "contains"))
            target_val = str(cfg.get("value", ""))
            src_val = merged_input.get(field) if (isinstance(merged_input, dict) and field) else merged_input
            src_str = self._as_text(src_val)
            matched = False
            if op == "equals":
                matched = src_str == target_val
            elif op == "not_equals":
                matched = src_str != target_val
            elif op == "contains":
                matched = target_val.lower() in src_str.lower()
            elif op == "non_empty":
                matched = bool(src_str.strip())
            elif op == "gt":
                matched = float(src_str) > float(target_val or 0)
            branch = "true" if matched else "false"
            return {"ok": True, "output": {"__branch__": branch, "matched": matched, "data": merged_input}}

        if t in ("switch", "router"):
            cases: dict[str, str] = cfg.get("cases") or {}
            src_str = self._as_text(merged_input).lower()
            chosen = "default"
            for handle, needle in cases.items():
                if str(needle).lower() in src_str:
                    chosen = handle
                    break
            return {"ok": True, "output": {"__branch__": chosen, "data": merged_input}}

        if t == "parallel_execution":
            return {"ok": True, "output": merged_input}

        if t == "merge":
            return {"ok": True, "output": upstream_map if upstream_map else merged_input}

        if t == "loop":
            max_iter = max(1, min(20, int(cfg.get("max_iterations", 3))))
            items = merged_input if isinstance(merged_input, list) else [merged_input] * max_iter
            return {"ok": True, "output": items[:max_iter]}

        if t == "retry":
            return {"ok": True, "output": merged_input}

        if t == "human_approval":
            ctx.node_states[node.id] = NodeExecutionState.WAITING.value
            fut = asyncio.get_running_loop().create_future()
            ctx.approval_futures[node.id] = fut
            await event_bus.emit(
                "approval_required",
                workflow_id=wf_id,
                execution_id=ex_id,
                node_id=node.id,
                payload={"prompt": cfg.get("prompt", "Approve action?"), "proposal": merged_input},
            )
            decision = await fut
            approved = bool(decision.get("approved", False))
            return {
                "ok": True,
                "output": {
                    "__branch__": "approved" if approved else "rejected",
                    "approved": approved,
                    "comment": decision.get("comment", ""),
                    "data": merged_input,
                },
            }

        # --- Category 6: Python & HTTP Nodes ---
        if t in ("python_function", "python_script", "custom_tool"):
            code = str(cfg.get("code", ""))
            timeout = min(30, int(cfg.get("timeout_sec", self.safety.python_timeout_sec)))
            res = await execute_restricted_python(code, inputs=merged_input if isinstance(merged_input, dict) else {"input": merged_input}, timeout_sec=timeout)
            if not res.get("ok"):
                return {"ok": False, "error": res.get("error", "RestrictedPython error")}
            return {"ok": True, "output": res.get("output")}

        if t in ("api_request", "http_client"):
            url = str(cfg.get("url", ""))
            method = str(cfg.get("method", "GET")).upper()
            if not url.startswith(("http://", "https://")):
                return {"ok": False, "error": "URL must begin with http:// or https://"}
            async with httpx.AsyncClient(timeout=15.0) as client:
                r = await client.request(
                    method,
                    url,
                    headers=cfg.get("headers") or {},
                    json=merged_input if method in ("POST", "PUT", "PATCH") and isinstance(merged_input, dict) else None,
                )
                try:
                    body = r.json()
                except Exception:
                    body = r.text[:4000]
                return {"ok": r.status_code < 400, "output": {"status": r.status_code, "data": body}, "error": "" if r.status_code < 400 else f"HTTP {r.status_code}"}

        if t == "file_reader":
            rel = str(cfg.get("path", ""))
            target = (ROOT_DIR / rel).resolve()
            if ROOT_DIR.resolve() not in target.parents and target != ROOT_DIR.resolve():
                return {"ok": False, "error": "Access outside workspace root denied"}
            if not target.is_file():
                return {"ok": False, "error": f"File not found: {rel}"}
            return {"ok": True, "output": target.read_text(encoding="utf-8", errors="replace")[: int(cfg.get("max_chars", 8000))]}

        if t == "file_writer":
            fname = Path(str(cfg.get("filename", "output.txt"))).name
            out_path = SAFE_OUTPUT_DIR / fname
            out_path.write_text(self._as_text(merged_input), encoding="utf-8")
            return {"ok": True, "output": {"written": str(out_path.relative_to(ROOT_DIR))}}

        if t == "json_transformer":
            data = merged_input if isinstance(merged_input, dict) else {"value": merged_input}
            pick = cfg.get("pick_keys") or []
            if pick:
                data = {k: data.get(k) for k in pick}
            return {"ok": True, "output": data}

        return {"ok": True, "output": merged_input}

    async def _run_agent_node(self, ctx: ActiveExecution, node: WorkflowNodeSchema, merged_input: Any) -> dict[str, Any]:
        cfg = node.config or {}
        wf_id = ctx.workflow.workflow_id
        ex_id = ctx.execution_id
        provider = str(cfg.get("provider") or self.safety.default_llm_provider)
        model = str(cfg.get("model") or self.safety.default_llm_model)
        system_prompt = str(cfg.get("system_prompt") or "You are an autonomous AgentFlow Studio agent.")
        max_iters = min(self.safety.max_agent_iterations, max(1, int(cfg.get("max_iterations", 5))))
        mcp_server_ids: list[str] = list(cfg.get("mcp_servers") or [])

        # Gather tools from requested connected MCP servers
        available_tools: list[dict[str, Any]] = []
        tool_to_server: dict[str, str] = {}
        for sid in mcp_server_ids:
            srv = mcp_manager.get_server(sid)
            if srv and not srv.connected:
                await mcp_manager.connect(sid)
            if srv and srv.connected:
                for tool in srv.tools:
                    available_tools.append(tool)
                    tool_to_server[tool["name"]] = sid

        # Retrieve memory context if configured
        mem_ns = str(cfg.get("memory_namespace", "")).strip()
        user_text = self._as_text(merged_input) or "Execute assigned mission."
        if mem_ns:
            hits = await memory_store.search(user_text, namespace=mem_ns, top_k=3)
            if hits:
                mem_ctx = "\n".join(f"- {h['content']}" for h in hits)
                user_text = f"Relevant Memory:\n{mem_ctx}\n\nTask:\n{user_text}"

        messages: list[dict[str, Any]] = [{"role": "user", "content": user_text}]
        actions_log: list[dict[str, Any]] = []
        total_tokens = 0
        final_text = ""

        for step_idx in range(max_iters):
            if ctx.cancelled:
                raise asyncio.CancelledError()
            await ctx.pause_event.wait()

            await event_bus.emit(
                "agent_thought_summary",
                workflow_id=wf_id,
                execution_id=ex_id,
                node_id=node.id,
                payload={"step": step_idx + 1, "summary": f"Agent querying {provider}/{model} with {len(available_tools)} tools"},
            )

            resp = await generate_llm_response(
                provider=provider,
                model=model,
                messages=messages,
                system_prompt=system_prompt,
                temperature=float(cfg.get("temperature", 0.3)),
                max_tokens=int(cfg.get("max_tokens", 2048)),
                tools=available_tools or None,
            )
            if not resp.get("ok"):
                return {"ok": False, "error": resp.get("error", "Agent LLM inference failed")}

            total_tokens += int(resp.get("tokens", 0) or 0)
            tool_calls = resp.get("tool_calls") or []
            final_text = resp.get("text") or final_text

            if not tool_calls:
                await event_bus.emit(
                    "agent_decision",
                    workflow_id=wf_id,
                    execution_id=ex_id,
                    node_id=node.id,
                    payload={"decision": "final_response", "step": step_idx + 1, "preview": final_text[:200]},
                )
                break

            messages.append({"role": "assistant", "content": resp.get("text", ""), "tool_calls": tool_calls})
            for tc in tool_calls:
                tname = tc["name"]
                targs = tc.get("arguments") or {}
                sid = tool_to_server.get(tname)
                await event_bus.emit(
                    "agent_decision",
                    workflow_id=wf_id,
                    execution_id=ex_id,
                    node_id=node.id,
                    payload={"decision": "invoke_tool", "tool": tname, "server_id": sid, "arguments": targs},
                )
                if sid:
                    t_res = await mcp_manager.call_tool(sid, tname, targs, workflow_id=wf_id, execution_id=ex_id, node_id=node.id)
                else:
                    t_res = {"ok": False, "error": f"Tool '{tname}' not bound to connected MCP server"}
                actions_log.append({"tool": tname, "arguments": targs, "result": t_res})
                messages.append({"role": "user", "tool_response": {"name": tname, "output": t_res}})

        if mem_ns and final_text:
            await memory_store.write(namespace=mem_ns, memory_type="conversation", key=node.id, content=final_text[:1500])

        return {
            "ok": True,
            "tokens": total_tokens,
            "output": {"text": final_text, "actions": actions_log, "steps": len(actions_log) + 1},
        }


workflow_engine = WorkflowEngine()
