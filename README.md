# Archon-Vector-AI-harness (NEXUS-OS + AgentFlow Studio)

**A unified, futuristic AI Agent Orchestration IDE and Windows Workstation Control System combining a PySide6 Sci-Fi HUD (`NEXUS-OS`), an embedded React Flow visual workflow studio (`AgentFlow Studio`), `FastMCP` tool orchestration, and real-time `Archon` autonomous execution.**

Control your Windows workstation—volume, media, brightness, screenshots, processes, desktop windows, clipboard, PowerShell, and power protocols—and build, debug, and watch multi-agent AI workflows execute **visually in real time** inside one unified desktop command center.

---

## Motive & Vision

Modern AI agent development suffers from three major disconnects:
1. **Black-Box Execution**: When an AI assistant calls tools via MCP, developers only see text logs instead of seeing which agent, node, or OS subsystem is active in real time.
2. **Fragmented Tooling**: Visual workflow builders (like Langflow), MCP server consoles, prompt labs, and OS automation scripts all live in separate windows and terminals.
3. **Unsafe & Non-Observable Local Automation**: Running AI-generated Python or desktop commands without sandboxing, approval gates, or live telemetry makes autonomous workflows risky.

**Archon-Vector-AI-harness** solves all three by embedding **AgentFlow Studio** directly inside **NEXUS-OS** and connecting both over **FastMCP** and **WebSockets**:
- **Whatever you ask Archon or an external MCP client (Antigravity, Claude Desktop, Cursor) to do**, you see it execute visually in real time inside NEXUS-OS and AgentFlow Studio.
- **Drag-and-drop workflows** drive real Python, LLM, Memory, and FastMCP tools—never fake mock animations.

---

## Core Applications Inside the Unified Platform

| Application / Subsystem | Technology | Primary Purpose |
| :--- | :--- | :--- |
| **NEXUS-OS Desktop HUD** | PySide6 (`form2.ui` + `window1.py`), `QWebEngineView` | Native dark-obsidian Windows control deck for hardware, processes, windows, clipboard, PowerShell, and embedded Studio hosting |
| **AgentFlow Studio IDE** | React, TypeScript, Vite, `@xyflow/react`, Tailwind, Zustand | Visual drag-and-drop node workflow designer with 54 node types, dual-layer engineering grid, live animated data packets, and full-screen maximize mode |
| **Archon Live Orchestrator** | FastAPI + Async Workflow Engine + WebSockets (`/ws/events`) | Natural-language mission dispatcher (`ask_archon`) and real-time MCP activity streamer syncing external MCP calls to the UI |
| **FastMCP Protocol Bus** | `fastmcp` (STDIO & Streamable HTTP) | Manages live MCP servers (`workspace-tools`, `nexus-scifi-controller`, `nexus-http-bus`), discovers schemas, and invokes tools |
| **NEXUS System Controller** | `psutil`, `pycaw`, `pyautogui`, `pygetwindow`, `comtypes` | Executes real Windows OS telemetry and desktop control exposed via 23 FastMCP tools |

---

## Visual Showcase

### 01 // NEXUS-OS Command Deck (Compact Collapsible Icon Sidebar & Neural Pipeline)
![NEXUS-OS Command Deck](data/screenshots/05-nexus-compact-icons.png)

### 02 // AgentFlow Studio Embedded Inside NEXUS-OS (Collapsed Icon Rail)
![AgentFlow Studio Embedded](data/screenshots/06-agentflow-embedded.png)

### 03 // Maximized Flow Designer (Dual-Layer Engineering Grid & Live Completed Nodes)
![Flow Designer Maximized](data/screenshots/07-flow-designer-maximized.png)

### 04 // AgentFlow Studio Command Center (Live Telemetry & Orchestration Topology)
![Command Center](data/screenshots/08-command-center.png)

### 05 // FastMCP Servers & Live Topology Bus (28 Discovered Tools)
![MCP Servers Topology](data/screenshots/09-mcp-topology.png)

### 06 // Agent Orchestration Topology, Process Matrix & Tactical Terminal
````carousel
![Command Deck Classic](data/screenshots/01-command-deck.png)
<!-- slide -->
![Agent Topology](data/screenshots/02-agent-topology.png)
<!-- slide -->
![Process Matrix](data/screenshots/03-process-matrix.png)
<!-- slide -->
![MCP & Terminal](data/screenshots/04-mcp-terminal.png)
````

---

## System Architecture & How It Works

```mermaid
flowchart LR
    U["Operator / External AI Client<br/>(Antigravity · Claude · Cursor)"] -->|"STDIO (main.py --stdio)<br/>or Streamable HTTP (:8765/mcp)"| MCP["NEXUS Embedded FastMCP Server<br/>(:8765)"]
    U -->|"Interactive UI / Archon Bar"| NEX["NEXUS-OS PySide6 HUD<br/>(window1.py + form2.ui)"]
    NEX -->|"Embedded QWebEngineView<br/>(:8000)"| AFS["AgentFlow Studio<br/>(React Flow + Zustand + Monaco)"]
    MCP -->|"Qt Signals (DashboardBridge)"| NEX
    MCP -->|"POST /api/archon/mcp-event"| BE["AgentFlow FastAPI Backend<br/>(:8000)"]
    AFS <-->|"REST API + WebSocket (/ws/events)"| BE
    BE -->|"DAG / Loop / Parallel Engine"| ENG["Workflow Runtime & Agent Loop"]
    ENG -->|"Stdio / Streamable HTTP"| MGR["FastMCP Client Manager"]
    MGR -->|"5 Workspace Tools"| WSRV["workspace-tools MCP"]
    MGR -->|"23 OS Control Tools"| MCP
    ENG -->|"Unified Adapters"| LLM["Gemini · OpenAI · Anthropic · Ollama"]
    ENG -->|"Isolated Subprocess"| PY["RestrictedPython Sandbox"]
    ENG -->|"SQLite + Fernet"| DB["SQLite Store & Encrypted Vault"]
    MCP -->|"Win32 / COM / psutil"| OS["Windows Workstation"]
```

### End-to-End Working Lifecycle

1. **Unified Startup (`python main.py`)**:
   - `Window1` starts two embedded servers in daemon threads:
     - **NEXUS FastMCP Server** on `http://127.0.0.1:8765/mcp` (exposing 23 Windows & Studio tools).
     - **AgentFlow Studio Server** on `http://127.0.0.1:8000` (serving the FastAPI API, `/ws/events` WebSocket bus, and the production React bundle from `frontend/dist`).
   - AgentFlow Studio auto-connects to `workspace-tools` (STDIO) and `nexus-http-bus` (`http://127.0.0.1:8765/mcp`), making all **28 live MCP tools** immediately available to visual agents.
2. **Real-Time Archon MCP Watch**:
   - Whenever **any** MCP client invokes a tool on `nexus-scifi-controller`, `execute_action()` in `main.py` updates the NEXUS-OS HUD widgets immediately via `DashboardBridge` Qt signals **and** streams `started` / `completed` / `failed` events to `/api/archon/mcp-event`, illuminating the **Archon Live Watch** bar and console inside AgentFlow Studio in real time.
3. **Visual Workflow Execution**:
   - Clicking **RUN** (or dispatching a command via **ASK ARCHON** / `ask_archon`) sends the Pydantic-validated graph to `WorkflowEngine` (`backend/app/runtime/engine.py`).
   - Ready nodes execute concurrently in topological waves (`asyncio.gather`), emitting `node_queued`, `node_started`, `tool_call_started`, `tool_call_completed`, `node_completed`, or `node_failed` events over `/ws/events`.
   - Active edges illuminate with animated SVG photon particles, and nodes pulse cyan (`RUNNING`), turn emerald (`COMPLETED`), amber (`WAITING` / `RETRYING`), or red (`FAILED`).

---

## Workflow Structure

Every workflow is stored in SQLite and exported as structured JSON inside `workflows/`:

```json
{
  "workflow_id": "tpl_mcp_desktop",
  "name": "02 // MCP Desktop & Telemetry Assistant",
  "description": "Collects live host telemetry & workspace files via FastMCP, merges them, and analyzes in RestrictedPython.",
  "nodes": [
    {
      "id": "in_1",
      "type": "user_input",
      "label": "Telemetry Trigger",
      "category": "io",
      "position": { "x": 60, "y": 180 },
      "config": { "text": "collect" }
    },
    {
      "id": "mcp_1",
      "type": "mcp_tool",
      "label": "FastMCP Host Telemetry",
      "category": "mcp",
      "position": { "x": 340, "y": 100 },
      "config": {
        "server_id": "workspace-tools",
        "tool_name": "get_host_telemetry",
        "arguments": {}
      }
    },
    {
      "id": "py_1",
      "type": "python_function",
      "label": "Diagnostics Analyzer",
      "category": "python",
      "position": { "x": 920, "y": 190 },
      "config": {
        "code": "def run(inputs):\n    return {'status': 'NOMINAL', 'inputs': inputs}"
      }
    }
  ],
  "edges": [
    { "id": "e1", "source": "in_1", "target": "mcp_1" }
  ]
}
```

### 54 Visual Node Types Across 7 Categories

| Category | Included Node Types |
| :--- | :--- |
| **AI / LLM (8)** | `llm_model`, `gemini_model`, `openai_model`, `anthropic_model`, `ollama_model`, `prompt_template`, `structured_output`, `json_parser` |
| **Agents (8)** | `ai_agent`, `planner_agent`, `research_agent`, `coding_agent`, `browser_agent`, `desktop_agent`, `supervisor_agent`, `multi_agent_coordinator` |
| **FastMCP (7)** | `mcp_server`, `mcp_tool`, `mcp_client`, `tool_discovery`, `tool_execution`, `mcp_resource`, `mcp_prompt` |
| **Memory (6)** | `conversation_memory`, `short_term_memory`, `long_term_memory`, `vector_store`, `memory_retrieval`, `memory_writer` |
| **Logic & Flow (9)** | `if_else`, `switch`, `router`, `loop`, `parallel_execution`, `merge`, `retry`, `delay`, `human_approval` |
| **Python & HTTP (8)** | `python_function`, `python_script`, `custom_tool`, `api_request`, `http_client`, `file_reader`, `file_writer`, `json_transformer` |
| **Input / Output (8)** | `user_input`, `text_input`, `image_input`, `file_input`, `webhook_input`, `text_output`, `json_output`, `notification` |

### 8 Built-In Starter Workflow Templates (`workflows/`)

1. `tpl_simple_llm` — Simple LLM Agent (`User Input → Prompt Template → Gemini → Output`)
2. `tpl_mcp_desktop` — MCP Desktop & Telemetry Assistant (runs locally with **zero API keys** via FastMCP + RestrictedPython)
3. `tpl_browser_auto` — Browser & API Research Agent
4. `tpl_multi_agent_research` — Multi-Agent Research System (parallel `Research` + `Coding` agents → `Coordinator`)
5. `tpl_rag_knowledge` — RAG Knowledge Assistant (`Vector Store` lookup → `LLM` → `Memory Writer`)
6. `tpl_coding_assistant` — AI Coding Assistant (`File Reader` → `Coding Agent`)
7. `tpl_supervisor_worker` — Supervisor & Worker Agents with `if_else` Quality Gate
8. `tpl_human_in_loop` — Human-in-the-Loop Approval Gate (`human_approval` modal pause before file write)

---

## Key Features & Agentic Automation Capabilities

- **Visual Flow Designer**: Infinite React Flow canvas with dual-layer engineering grid (`24px` minor / `120px` major lines), drag-and-drop node library, auto-layout, minimap, undo/redo, right-click context menu, JSON export/import, and **1-click `MAXIMIZE` / `RESTORE`** full-screen mode.
- **Agentic Tool-Calling Loops**: Agent nodes automatically bind tools from selected connected FastMCP servers, inject relevant vector memory context, execute multi-step LLM + MCP tool loops (up to configurable `max_iterations`), and emit safe decision/thought summaries.
- **Control Flow & Safety Guardrails**:
  - **Parallel branches** execute concurrently via `asyncio.gather`.
  - **Conditional branching** (`if_else`, `switch`, `router`) dynamically activates only matching edges and skips unselected branches.
  - **Human-in-the-Loop (`human_approval`)** pauses workflow execution and prompts the operator in real time to Approve or Reject sensitive actions.
  - **Isolated Python Sandbox**: User Python nodes execute in a separate worker subprocess via `RestrictedPython` (`os`, `sys`, `subprocess`, and dangerous builtins blocked).
  - **Encrypted Credential Vault**: API keys are encrypted at rest with Fernet (`cryptography`) in SQLite and never exposed in plaintext to the browser or logs.
- **Developer Labs & Monitoring**:
  - **Command Center**: Live `psutil` CPU/RAM/Disk & `nvidia-smi` GPU telemetry, Recharts graphs, and central hub-and-spoke topology.
  - **MCP Console**: Register STDIO or Streamable HTTP MCP servers, import `mcpServers` JSON, test tools interactively with schema inspection, and drag discovered tools straight onto the canvas.
  - **Agent Registry**: Create, duplicate, edit, and directly test reusable agents.
  - **Prompt Laboratory**: Variable injection (`{{user_input}}`, `{{agent_memory}}`), live rendered preview, LLM testing, and version history.
  - **Memory Manager**: Inspect, write, clear, and run cosine similarity searches across SQLite-backed memory namespaces.
  - **Execution History & Traces**: Inspect every past workflow run and per-node input/output/duration/token breakdown.

---

## Use Cases, Applications & How It Boosts Productivity

### Core Use Cases & Real-World Applications
1. **Autonomous Workstation Assistant ("Archon Mode")**: Ask Archon (`"check CPU load, list open browser windows, and save a diagnostic report"`) and watch the orchestrator plan, invoke FastMCP OS tools, and display results visually in seconds.
2. **Multi-Agent Research & Coding Pipelines**: Fan out a goal across parallel `Planner`, `Research`, and `Coding` agents connected to workspace file tools and HTTP APIs, then merge outputs through a `Supervisor` quality gate.
3. **MCP Server Development & Debugging**: Connect any custom `FastMCP` STDIO or Streamable HTTP server, inspect its auto-discovered JSON schemas, test individual tools interactively, and wire them into visual pipelines without writing boilerplate glue code.
4. **Human-Gated IT & DevOps Automation**: Combine PowerShell inspection, API webhooks, RestrictedPython data transforms, and `human_approval` checkpoints to automate repetitive diagnostics safely.
5. **Local-First Private AI Workflows**: Run end-to-end agent pipelines with local **Ollama** models + local SQLite Vector Memory + local FastMCP servers without sending sensitive data to external clouds.

### How It Boosts Productivity
- **Zero Context-Switching**: Control Windows processes/windows/shell, manage MCP servers, edit prompts/Python, and run multi-agent graphs from a single desktop HUD (`Ctrl+K`, `Ctrl+B`, `F11`, `Esc`).
- **10x Faster Agent Debugging**: Instead of reading flat terminal logs, immediately see which node bottlenecked (`duration_ms`), failed, or triggered a branch—and inspect its exact JSON input/output in the Right Inspector.
- **Reusable Building Blocks**: Save custom Python components, prompt versions, agent personas, and workflow templates once and reuse them across projects.
- **Safe Rapid Iteration**: Isolated `RestrictedPython` subprocesses, retry policies, step-debug mode, and approval gates let you iterate fast without risking your host environment.

---

## FastMCP Tool Reference (23 Exposed Tools)

| Category | MCP Tool | Description |
| :--- | :--- | :--- |
| **AgentFlow & Archon** | `open_agentflow_studio` | Switch NEXUS-OS to `05 AgentFlow Studio` and navigate to any section |
| | `list_agentflow_workflows` | List saved workflows in AgentFlow Studio |
| | `run_agentflow_workflow` | Execute a workflow and animate nodes/edges live inside NEXUS-OS |
| | `ask_archon` | Send a natural-language directive to Archon across MCP & LLMs |
| **HUD & Telemetry** | `get_dashboard_state` | Live CPU, RAM, Disk, Battery, Network I/O, audio, brightness, and HUD state |
| | `set_hud_theme` | Switch theme: `obsidian_neural`, `crimson_kernel`, `cyber_cyan`, `amber_breaker` |
| | `switch_hud_tab` | Navigate tabs: `command`, `topology`, `processes`, `mcp`, `agentflow` |
| | `send_hud_alert` | Display a tactical alert banner inside NEXUS-OS |
| | `launch_dashboard_gui` | Spawn the PySide6 dashboard if not already open |
| **Audio & Media** | `set_computer_volume` / `set_computer_mute` | Control Windows master speaker volume (`0–100`) & mute with HUD sync |
| | `media_control` | Trigger `play_pause`, `next`, `prev`, `stop`, `vol_up`, `vol_down` |
| **Display & Optics** | `set_screen_brightness` | Adjust primary monitor brightness (`0–100`) with HUD sync |
| | `capture_screenshot` | Save full-screen PNG to `data/captures/` and preview in HUD |
| **Processes & Windows** | `list_running_processes` / `terminate_process` | Query sorted/filtered processes and safely terminate non-kernel PIDs |
| | `list_open_windows` / `control_desktop_window` | List windows and `focus`, `minimize`, `maximize`, `restore`, or `close` |
| **Apps, Clipboard & Shell** | `launch_application` | Launch aliases (`notepad`, `calc`, `explorer`, `terminal`, `taskmgr`, `settings`, `edge`, `chrome`), paths, or URLs |
| | `read_clipboard` / `write_clipboard` | Read or write the Windows system clipboard |
| | `execute_powershell` | Execute a PowerShell command with timeout protection |
| **Power Protocols** | `system_power_action` | `lock`, `cancel_shutdown`, or (`confirm=True`) `sleep`, `restart`, `shutdown` |

---

## Project Structure

```text
nexus-scifi-controller/
├── main.py                              # NEXUS-OS entrypoint, SystemController, FastMCP (:8765), EmbeddedAgentFlowServer (:8000)
├── window1.py                           # PySide6 Window1 HUD, compact/icon collapsible sidebar, Studio fullscreen, SVG views
├── form2.ui / form2_ui.py               # Figma-matched Qt Designer UI & compiled module
├── start_agentflow.ps1                  # Standalone dev launcher (Backend :8000 + Vite :5173)
├── docker-compose.yml / .env.example    # Container & environment configuration
├── requirements.txt                     # Python dependencies
├── backend/
│   ├── main.py                          # AgentFlow Studio FastAPI app, WebSocket /ws/events, static frontend mount
│   └── app/
│       ├── config.py                    # Paths & RuntimeSafetySettings
│       ├── api/                         # workflows, executions, mcp, agents, studio, archon routers
│       ├── runtime/                     # Async DAG/loop/branching execution engine & 8 starter templates
│       ├── mcp/manager.py               # Real FastMCP Client Manager (STDIO & Streamable HTTP)
│       ├── llm/providers.py             # Gemini, OpenAI, Anthropic, Ollama & OpenAI-compatible adapters
│       ├── memory/store.py              # SQLite memory & cosine similarity vector store
│       ├── nodes/catalog.py             # 54 visual node definitions
│       ├── security/                    # Fernet CredentialVault & isolated RestrictedPython sandbox
│       └── database/                    # Async SQLAlchemy ORM models & SQLite session
├── frontend/
│   ├── package.json
│   └── src/
│       ├── App.tsx                      # AgentFlow Studio shell & maximize orchestration
│       ├── components/canvas/           # React Flow designer with dual-layer engineering grid
│       ├── components/nodes/ & edges/   # Custom status-aware nodes & animated photon edges
│       ├── components/panels/           # LeftSidebar, TopCommandBar, ArchonLiveBar, RightInspector, BottomConsole
│       ├── pages/                       # CommandCenter, McpConsole, AgentRegistry, DevLabs, Operations
│       ├── hooks/useRuntimeWebSocket.ts # Live WebSocket state & animation synchronization
│       └── stores/studioStore.ts        # Zustand studio state & undo/redo history
├── mcp_servers/
│   └── workspace_tools_mcp.py           # Built-in FastMCP server (telemetry, workspace files, JSON, HTTP fetch)
├── workflows/                           # Saved & starter template workflow JSON definitions
├── tests/
│   └── test_backend.py                  # Automated pytest suite (FastMCP, Sandbox, DAG, WebSockets, Archon)
└── data/
    ├── *.svg                            # Animated Sci-Fi SVGs (hero-banner, agent-flow, mcp-bus, telemetry-core, resource-sankey)
    └── screenshots/                     # Documentation preview screenshots
```

---

## Installation & Quick Start

### 1. Install Dependencies (Windows, Python 3.11+, Node.js 20+)

```powershell
# Python environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Frontend dependencies & production bundle (already built in frontend/dist)
cd frontend
npm install
npm run build
cd ..
```

### 2. Launch the Unified NEXUS-OS + AgentFlow Studio Application

```powershell
.\.venv\Scripts\python.exe main.py
```

This single command starts:
- **NEXUS-OS Desktop Window** with the **`05 AgentFlow Studio`** tab embedded natively
- **Embedded FastMCP Server** at `http://127.0.0.1:8765/mcp`
- **Embedded AgentFlow Studio Backend & UI** at `http://127.0.0.1:8000`

*(Optional)* For frontend hot-reload development outside NEXUS-OS:
```powershell
.\start_agentflow.ps1
# Opens FastAPI on :8000 and Vite React dev server on http://127.0.0.1:5173
```

### 3. Keyboard Shortcuts & Quick Commands

| Shortcut / Command | Action |
| :--- | :--- |
| `Ctrl + K` | Focus NEXUS-OS Quick Command Bar (`mute`, `screenshot`, `archon <task>`, `studio`, `fullscreen`, `lock`, or app name) |
| `Ctrl + B` | Collapse / expand NEXUS-OS left icon navigation rail (`54px` ↔ `174px`) |
| `F11` | Toggle embedded AgentFlow Studio fullscreen inside NEXUS-OS |
| `Esc` | Exit Flow Designer maximize / Studio fullscreen back to normal |

### 4. Connect Antigravity / Claude Desktop / Cursor via MCP

Add to your `mcp_config.json`:

```json
{
  "mcpServers": {
    "nexus-scifi-controller": {
      "command": "C:\\path\\to\\nexus-scifi-controller\\.venv\\Scripts\\python.exe",
      "args": [
        "C:\\path\\to\\nexus-scifi-controller\\main.py",
        "--stdio"
      ],
      "cwd": "C:\\path\\to\\nexus-scifi-controller"
    }
  }
}
```

### 5. Run Automated Verification Tests

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_backend.py -v
```
