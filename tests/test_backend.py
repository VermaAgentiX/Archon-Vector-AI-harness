"""Automated backend verification suite for AgentFlow Studio."""

from __future__ import annotations

import sys
import time
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.main import app


def test_health_and_catalog():
    with TestClient(app) as client:
        r = client.get("/health")
        assert r.status_code == 200
        assert r.json()["status"] == "ok"

        cat = client.get("/api/nodes/catalog")
        assert cat.status_code == 200
        assert cat.json()["count"] >= 45


def test_fastmcp_real_discovery_and_execution():
    with TestClient(app) as client:
        srvs = client.get("/api/mcp/servers").json()["servers"]
        ws = next(s for s in srvs if s["server_id"] == "workspace-tools")
        assert ws["connected"] is True
        tool_names = [t["name"] for t in ws["tools"]]
        assert "get_host_telemetry" in tool_names

        call_res = client.post(
            "/api/mcp/servers/workspace-tools/tools/call",
            json={"tool_name": "get_host_telemetry", "arguments": {}},
        )
        assert call_res.status_code == 200
        body = call_res.json()
        assert body["ok"] is True
        assert "cpu_percent" in body["output"]


def test_restricted_python_sandbox_blocks_os():
    with TestClient(app) as client:
        safe = client.post(
            "/api/components/test",
            json={"code": "def run(inputs):\n    return {'sum': inputs['a'] + inputs['b']}", "inputs": {"a": 4, "b": 6}},
        )
        assert safe.status_code == 200
        assert safe.json()["ok"] is True
        assert safe.json()["output"] == {"sum": 10}

        unsafe = client.post(
            "/api/components/test",
            json={"code": "import os\nresult = os.listdir('.')", "inputs": {}},
        )
        assert unsafe.status_code == 200
        assert unsafe.json()["ok"] is False
        assert "blocked" in unsafe.json()["error"].lower()


def test_end_to_end_workflow_execution_and_websocket():
    with TestClient(app) as client:
        with client.websocket_connect("/ws/events") as ws:
            start = client.post("/api/executions/start", json={"workflow_id": "tpl_mcp_desktop", "inputs": {}})
            assert start.status_code == 200
            exec_id = start.json()["execution_id"]

            seen_types = set()
            for _ in range(40):
                evt = ws.receive_json()
                if evt.get("execution_id") == exec_id:
                    seen_types.add(evt["event_type"])
                    if evt["event_type"] in ("workflow_completed", "workflow_failed"):
                        assert evt["event_type"] == "workflow_completed", evt
                        break

            assert "workflow_started" in seen_types
            assert "node_started" in seen_types
            assert "node_completed" in seen_types
            assert "tool_call_started" in seen_types
            assert "tool_call_completed" in seen_types
            assert "workflow_completed" in seen_types

            detail = client.get(f"/api/executions/{exec_id}").json()
            assert detail["status"] == "COMPLETED"
            assert detail["outputs"]["py_1"]["workspace_entries"] >= 1


def test_conditional_branching_and_memory():
    with TestClient(app) as client:
        # Memory write & semantic search
        w = client.post("/api/memory", json={"namespace": "test_ns", "memory_type": "long_term", "content": "FastMCP connects tools over STDIO and Streamable HTTP"})
        assert w.status_code == 200
        s = client.get("/api/memory/search", params={"query": "FastMCP STDIO"}).json()
        assert len(s["matches"]) >= 1

        # Conditional if_else workflow
        wf = {
            "workflow_id": "wf_cond_test",
            "name": "Conditional Test",
            "nodes": [
                {"id": "in1", "type": "text_input", "label": "In", "category": "io", "config": {"text": "status_ok"}},
                {"id": "if1", "type": "if_else", "label": "Gate", "category": "logic", "config": {"operator": "contains", "value": "ok"}},
                {"id": "t1", "type": "text_output", "label": "TrueOut", "category": "io", "config": {}},
                {"id": "f1", "type": "text_output", "label": "FalseOut", "category": "io", "config": {}},
            ],
            "edges": [
                {"id": "e1", "source": "in1", "target": "if1"},
                {"id": "e2", "source": "if1", "sourceHandle": "true", "target": "t1"},
                {"id": "e3", "source": "if1", "sourceHandle": "false", "target": "f1"},
            ],
        }
        start = client.post("/api/executions/start", json={"workflow": wf, "inputs": {}})
        assert start.status_code == 200
        exec_id = start.json()["execution_id"]
        for _ in range(20):
            time.sleep(0.15)
            d = client.get(f"/api/executions/{exec_id}").json()
            if d["status"] in ("COMPLETED", "FAILED"):
                break
        assert d["status"] == "COMPLETED"
        assert "t1" in d["outputs"]
        assert "f1" not in d["outputs"]


def test_archon_live_mcp_event_broadcast():
    with TestClient(app) as client:
        with client.websocket_connect("/ws/events") as ws:
            res = client.post(
                "/api/archon/mcp-event",
                json={
                    "source": "nexus-scifi-controller",
                    "stage": "completed",
                    "tool_name": "set_computer_volume",
                    "params": {"percent": 42},
                    "result": {"ok": True, "volume": 42},
                    "duration_ms": 12.5,
                },
            )
            assert res.status_code == 200
            seen = set()
            for _ in range(80):
                evt = ws.receive_json()
                if evt.get("workflow_id") == "archon_live":
                    seen.add(evt.get("event_type"))
                if "archon_activity" in seen and "tool_call_completed" in seen:
                    break
            assert "archon_activity" in seen
            assert "tool_call_completed" in seen

