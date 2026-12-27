"""8 Starter Workflow Templates for AgentFlow Studio."""

from __future__ import annotations

from typing import Any

STARTER_TEMPLATES: list[dict[str, Any]] = [
    {
        "workflow_id": "tpl_simple_llm",
        "name": "01 // Simple LLM Agent",
        "description": "User Input -> Prompt Template -> Gemini LLM -> Text Output",
        "tags": ["starter", "llm"],
        "nodes": [
            {"id": "input_1", "type": "user_input", "label": "Mission Input", "category": "io", "position": {"x": 80, "y": 180}, "config": {"text": "Summarize the 3 pillars of reliable autonomous AI agents."}},
            {"id": "prompt_1", "type": "prompt_template", "label": "Mission Prompt", "category": "ai_llm", "position": {"x": 360, "y": 180}, "config": {"template": "Respond concisely in 3 bullet points:\n\n{{input}}"}},
            {"id": "llm_1", "type": "gemini_model", "label": "Gemini 2.5 Flash", "category": "ai_llm", "position": {"x": 650, "y": 180}, "config": {"provider": "gemini", "model": "gemini-2.5-flash", "temperature": 0.3}},
            {"id": "out_1", "type": "text_output", "label": "Briefing Output", "category": "io", "position": {"x": 940, "y": 180}, "config": {}},
        ],
        "edges": [
            {"id": "e1", "source": "input_1", "target": "prompt_1"},
            {"id": "e2", "source": "prompt_1", "target": "llm_1"},
            {"id": "e3", "source": "llm_1", "target": "out_1"},
        ],
    },
    {
        "workflow_id": "tpl_mcp_desktop",
        "name": "02 // MCP Desktop & Telemetry Assistant",
        "description": "Fetches live host telemetry via FastMCP workspace-tools, processes in Python, and outputs structured report (runs with zero API keys!).",
        "tags": ["starter", "mcp", "local"],
        "nodes": [
            {"id": "in_1", "type": "user_input", "label": "Telemetry Trigger", "category": "io", "position": {"x": 60, "y": 180}, "config": {"text": "collect"}},
            {"id": "mcp_1", "type": "mcp_tool", "label": "FastMCP Host Telemetry", "category": "mcp", "position": {"x": 340, "y": 100}, "config": {"server_id": "workspace-tools", "tool_name": "get_host_telemetry", "arguments": {}}},
            {"id": "mcp_2", "type": "mcp_tool", "label": "FastMCP Workspace Scan", "category": "mcp", "position": {"x": 340, "y": 280}, "config": {"server_id": "workspace-tools", "tool_name": "list_workspace_files", "arguments": {"limit": 12}}},
            {"id": "merge_1", "type": "merge", "label": "Merge Telemetry", "category": "logic", "position": {"x": 650, "y": 190}, "config": {}},
            {"id": "py_1", "type": "python_function", "label": "Diagnostics Analyzer", "category": "python", "position": {"x": 920, "y": 190}, "config": {"code": "def run(inputs):\n    tel = inputs.get('mcp_1', {})\n    files = inputs.get('mcp_2', {}).get('items', [])\n    return {\n        'status': 'NOMINAL' if tel.get('cpu_percent', 0) < 85 else 'HIGH_LOAD',\n        'cpu_percent': tel.get('cpu_percent'),\n        'ram_percent': tel.get('ram_percent'),\n        'workspace_entries': len(files),\n    }"}},
            {"id": "out_1", "type": "json_output", "label": "Diagnostics Output", "category": "io", "position": {"x": 1200, "y": 190}, "config": {}},
        ],
        "edges": [
            {"id": "e1", "source": "in_1", "target": "mcp_1"},
            {"id": "e2", "source": "in_1", "target": "mcp_2"},
            {"id": "e3", "source": "mcp_1", "target": "merge_1"},
            {"id": "e4", "source": "mcp_2", "target": "merge_1"},
            {"id": "e5", "source": "merge_1", "target": "py_1"},
            {"id": "e6", "source": "py_1", "target": "out_1"},
        ],
    },
    {
        "workflow_id": "tpl_browser_auto",
        "name": "03 // Browser & API Research Agent",
        "description": "HTTP API fetch -> JSON Parser -> Research Agent synthesis",
        "tags": ["starter", "browser", "api"],
        "nodes": [
            {"id": "in_1", "type": "user_input", "label": "Endpoint Target", "category": "io", "position": {"x": 80, "y": 180}, "config": {"text": "Inspect API payload"}},
            {"id": "http_1", "type": "http_client", "label": "Fetch Endpoint", "category": "python", "position": {"x": 350, "y": 180}, "config": {"method": "GET", "url": "https://httpbin.org/json"}},
            {"id": "agent_1", "type": "browser_agent", "label": "Browser Research Agent", "category": "agent", "position": {"x": 640, "y": 180}, "config": {"provider": "gemini", "model": "gemini-2.5-flash", "mcp_servers": ["workspace-tools"], "max_iterations": 4}},
            {"id": "out_1", "type": "text_output", "label": "Report Output", "category": "io", "position": {"x": 940, "y": 180}, "config": {}},
        ],
        "edges": [
            {"id": "e1", "source": "in_1", "target": "http_1"},
            {"id": "e2", "source": "http_1", "target": "agent_1"},
            {"id": "e3", "source": "agent_1", "target": "out_1"},
        ],
    },
    {
        "workflow_id": "tpl_multi_agent_research",
        "name": "04 // Multi-Agent Research System",
        "description": "Planner -> Parallel Research & Coding Agents -> Multi-Agent Coordinator",
        "tags": ["starter", "multi-agent"],
        "nodes": [
            {"id": "in_1", "type": "user_input", "label": "Objective", "category": "io", "position": {"x": 60, "y": 200}, "config": {"text": "Design an observable retry policy for MCP tool invocations."}},
            {"id": "plan_1", "type": "planner_agent", "label": "Planner Agent", "category": "agent", "position": {"x": 320, "y": 200}, "config": {"provider": "gemini", "model": "gemini-2.5-flash"}},
            {"id": "res_1", "type": "research_agent", "label": "Research Agent", "category": "agent", "position": {"x": 610, "y": 90}, "config": {"provider": "gemini", "model": "gemini-2.5-flash", "mcp_servers": ["workspace-tools"]}},
            {"id": "code_1", "type": "coding_agent", "label": "Coding Agent", "category": "agent", "position": {"x": 610, "y": 310}, "config": {"provider": "gemini", "model": "gemini-2.5-flash"}},
            {"id": "coord_1", "type": "multi_agent_coordinator", "label": "Coordinator", "category": "agent", "position": {"x": 910, "y": 200}, "config": {"provider": "gemini", "model": "gemini-2.5-flash"}},
            {"id": "out_1", "type": "text_output", "label": "Final Spec", "category": "io", "position": {"x": 1190, "y": 200}, "config": {}},
        ],
        "edges": [
            {"id": "e1", "source": "in_1", "target": "plan_1"},
            {"id": "e2", "source": "plan_1", "target": "res_1"},
            {"id": "e3", "source": "plan_1", "target": "code_1"},
            {"id": "e4", "source": "res_1", "target": "coord_1"},
            {"id": "e5", "source": "code_1", "target": "coord_1"},
            {"id": "e6", "source": "coord_1", "target": "out_1"},
        ],
    },
    {
        "workflow_id": "tpl_rag_knowledge",
        "name": "05 // RAG Knowledge Assistant",
        "description": "Queries Vector Store memory -> Prompt Template -> LLM -> Memory Writer",
        "tags": ["starter", "rag", "memory"],
        "nodes": [
            {"id": "in_1", "type": "user_input", "label": "Knowledge Query", "category": "io", "position": {"x": 80, "y": 180}, "config": {"text": "What FastMCP tools are available?"}},
            {"id": "vec_1", "type": "vector_store", "label": "Vector Store Lookup", "category": "memory", "position": {"x": 360, "y": 180}, "config": {"namespace": "knowledge", "top_k": 5}},
            {"id": "llm_1", "type": "gemini_model", "label": "Grounded Synthesizer", "category": "ai_llm", "position": {"x": 650, "y": 180}, "config": {"provider": "gemini", "model": "gemini-2.5-flash"}},
            {"id": "mem_w", "type": "memory_writer", "label": "Save Interaction", "category": "memory", "position": {"x": 940, "y": 180}, "config": {"namespace": "knowledge", "memory_type": "long_term"}},
        ],
        "edges": [
            {"id": "e1", "source": "in_1", "target": "vec_1"},
            {"id": "e2", "source": "vec_1", "target": "llm_1"},
            {"id": "e3", "source": "llm_1", "target": "mem_w"},
        ],
    },
    {
        "workflow_id": "tpl_coding_assistant",
        "name": "06 // AI Coding Assistant",
        "description": "Reads workspace file -> Coding Agent -> RestrictedPython verification",
        "tags": ["starter", "coding"],
        "nodes": [
            {"id": "in_1", "type": "file_input", "label": "Source File", "category": "io", "position": {"x": 80, "y": 180}, "config": {"path": "requirements.txt"}},
            {"id": "fr_1", "type": "file_reader", "label": "Read File", "category": "python", "position": {"x": 350, "y": 180}, "config": {"path": "requirements.txt", "max_chars": 3000}},
            {"id": "code_1", "type": "coding_agent", "label": "Coding Agent", "category": "agent", "position": {"x": 640, "y": 180}, "config": {"provider": "gemini", "model": "gemini-2.5-flash"}},
            {"id": "out_1", "type": "text_output", "label": "Code Review", "category": "io", "position": {"x": 930, "y": 180}, "config": {}},
        ],
        "edges": [
            {"id": "e1", "source": "in_1", "target": "fr_1"},
            {"id": "e2", "source": "fr_1", "target": "code_1"},
            {"id": "e3", "source": "code_1", "target": "out_1"},
        ],
    },
    {
        "workflow_id": "tpl_supervisor_worker",
        "name": "07 // Supervisor & Worker Agents",
        "description": "Worker AI Agent -> Supervisor Review -> If/Else Quality Gate",
        "tags": ["starter", "supervisor"],
        "nodes": [
            {"id": "in_1", "type": "user_input", "label": "Task Spec", "category": "io", "position": {"x": 60, "y": 180}, "config": {"text": "Audit system processes and recommend optimizations."}},
            {"id": "worker_1", "type": "ai_agent", "label": "Worker Agent", "category": "agent", "position": {"x": 340, "y": 180}, "config": {"provider": "gemini", "model": "gemini-2.5-flash", "mcp_servers": ["workspace-tools"]}},
            {"id": "sup_1", "type": "supervisor_agent", "label": "Supervisor Agent", "category": "agent", "position": {"x": 630, "y": 180}, "config": {"provider": "gemini", "model": "gemini-2.5-flash"}},
            {"id": "gate_1", "type": "if_else", "label": "Quality Gate", "category": "logic", "position": {"x": 910, "y": 180}, "config": {"operator": "non_empty", "value": ""}},
            {"id": "out_pass", "type": "text_output", "label": "Approved Output", "category": "io", "position": {"x": 1190, "y": 100}, "config": {}},
            {"id": "out_fail", "type": "notification", "label": "Escalation Alert", "category": "io", "position": {"x": 1190, "y": 270}, "config": {"title": "Supervisor Rejected", "level": "WARNING"}},
        ],
        "edges": [
            {"id": "e1", "source": "in_1", "target": "worker_1"},
            {"id": "e2", "source": "worker_1", "target": "sup_1"},
            {"id": "e3", "source": "sup_1", "target": "gate_1"},
            {"id": "e4", "source": "gate_1", "sourceHandle": "true", "target": "out_pass"},
            {"id": "e5", "source": "gate_1", "sourceHandle": "false", "target": "out_fail"},
        ],
    },
    {
        "workflow_id": "tpl_human_in_loop",
        "name": "08 // Human-in-the-Loop Approval Gate",
        "description": "Prepares payload in Python -> Pauses for Human Approval -> Routes Approved / Rejected",
        "tags": ["starter", "hitl", "safety"],
        "nodes": [
            {"id": "in_1", "type": "user_input", "label": "Action Proposal", "category": "io", "position": {"x": 80, "y": 180}, "config": {"text": "Write diagnostic audit file to workspace."}},
            {"id": "py_1", "type": "python_function", "label": "Prepare Payload", "category": "python", "position": {"x": 350, "y": 180}, "config": {"code": "def run(inputs):\n    return {'proposal': inputs, 'risk': 'LOW', 'requires_approval': True}"}},
            {"id": "hitl_1", "type": "human_approval", "label": "Operator Approval", "category": "logic", "position": {"x": 640, "y": 180}, "config": {"prompt": "Approve writing diagnostic file?"}},
            {"id": "fw_1", "type": "file_writer", "label": "Write Audit Log", "category": "python", "position": {"x": 940, "y": 100}, "config": {"filename": "audit_approved.json"}},
            {"id": "rej_1", "type": "notification", "label": "Aborted Notice", "category": "io", "position": {"x": 940, "y": 270}, "config": {"title": "Action Rejected", "level": "WARNING"}},
        ],
        "edges": [
            {"id": "e1", "source": "in_1", "target": "py_1"},
            {"id": "e2", "source": "py_1", "target": "hitl_1"},
            {"id": "e3", "source": "hitl_1", "sourceHandle": "approved", "target": "fw_1"},
            {"id": "e4", "source": "hitl_1", "sourceHandle": "rejected", "target": "rej_1"},
        ],
    },
]
