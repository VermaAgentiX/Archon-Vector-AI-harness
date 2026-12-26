# Archon-Vector-AI-harness (NEXUS-OS)

**A futuristic PySide6 desktop control harness with responsive animated Sci-Fi SVGs, Figma-to-Qt Designer UI (`form2.ui`), and an embedded FastMCP server for AI agent orchestration.**

Control your Windows workstation—volume, media, brightness, screenshots, processes, desktop windows, clipboard, PowerShell, and power protocols—both interactively from a dark-obsidian Sci-Fi HUD and programmatically from AI agents (Antigravity, Claude Desktop, Cursor, or any MCP client).

---

## Dashboard Preview

### 01 // Command Deck (Hero Neural Pipeline & Hardware Control Nodes)
![Command Deck](data/screenshots/01-command-deck.png)

### 02 // Agent Orchestration Topology & Telemetry Core
![Agent Topology](data/screenshots/02-agent-topology.png)

### 03 // Process Matrix & Desktop Window Orchestrator
![Process Matrix](data/screenshots/03-process-matrix.png)

### 04 // FastMCP Neural Bus & PowerShell Tactical Terminal
![MCP & Terminal](data/screenshots/04-mcp-terminal.png)

---

## Architecture & Workflow

The harness follows a clean separation between **design (`form2.ui`)**, **presentation (`window1.py`)**, **system execution + MCP (`main.py`)**, and **responsive vector assets (`data/`)**.

```mermaid
flowchart LR
    A["Figma Design Prototype"] -->|"Design Tokens & QSS"| B["form2.ui (Qt Designer XML)"]
    B -->|"QUiLoader"| C["Window1 (PySide6 GUI)"]
    D["data/*.svg"] -->|"ResponsiveSvgView (QWebEngineView)"| C
    E["AI Agent (Antigravity / IDE)"] -->|"STDIO (main.py --stdio)"| F["FastMCP Proxy / Bridge"]
    E -->|"Streamable HTTP (:8765/mcp)"| G["Embedded FastMCP Server"]
    F -->|"POST /api/invoke"| G
    G -->|"Qt Signals (DashboardBridge)"| C
    G -->|"Win32 / COM / psutil"| H["SystemController (Windows OS)"]
    C -->|"Direct Controls"| H
```

### End-to-End Execution Workflow

1. **Design-to-Qt Pipeline**:
   - The multi-screen dark-obsidian UI was prototyped in Figma (`#050608` canvas, `#080B11` panels, `#0C111A` cards, `#1B2433` borders, `#10F5A0` emerald, `#58A6FF` cyan, `#8B7CFF` violet, `#FFB454` amber, `#F43F5E` danger) and exported into `form2.ui` with embedded QSS so **Qt Designer** opens and renders the exact theme natively.
2. **Responsive Animated SVGs**:
   - `ResponsiveSvgView` in `window1.py` loads `data/*.svg` into `QWebEngineView` (`100vw × 100vh`, `preserveAspectRatio="xMidYMid meet"`), preserving 60 FPS CSS `@keyframes`, `<animateMotion>` photon packets, and Gaussian glow filters (with automatic `QSvgWidget` fallback).
3. **Dual-Transport FastMCP Harness**:
   - **GUI Mode (`python main.py`)**: Starts `Window1` and launches an embedded `uvicorn` + `FastMCP` Streamable HTTP server on `http://127.0.0.1:8765/mcp` (plus `/health` and `/api/invoke`). Every MCP tool call updates UI controls via thread-safe `DashboardBridge` Qt signals and logs to the live stream dock.
   - **STDIO Mode (`python main.py --stdio`)**: Acts as an MCP STDIO server for Antigravity/Claude/Cursor. When the GUI is running, it proxies calls to `http://127.0.0.1:8765/api/invoke` for real-time UI sync; when the GUI is closed, it runs `SystemController` tools directly and can spawn the GUI via `launch_dashboard_gui`.

---

## Project Structure

```text
Archon-Vector-AI-harness/
├── main.py                  # SystemController (Win32/psutil/pycaw) + FastMCP server + entrypoint
├── window1.py               # Window1(QMainWindow), QUiLoader binding, ResponsiveSvgView, themes
├── form2.ui                 # Complete Figma-matched Qt Designer UI (with embedded QSS)
├── form2_ui.py              # Compiled Python UI module from form2.ui
├── form1.ui                 # Initial Qt Designer UI layout
├── form1_ui.py              # Compiled Python UI module from form1.ui
├── requirements.txt         # Python dependencies
├── README.md
└── data/
    ├── hero-banner.svg      # Isometric multi-stage neural pipeline hero SVG
    ├── agent-flow.svg       # Multi-agent orchestration topology SVG
    ├── mcp-bus.svg          # MCP Servers standard bus SVG
    ├── telemetry-core.svg   # Concentric telemetry core & circuit breaker gauge SVG
    ├── resource-sankey.svg  # Kernel bus Sankey flow & spike-train oscilloscope SVG
    └── screenshots/         # Dashboard preview images
```

---

## Features & FastMCP Tool Reference

All **19 tools** exposed by `FastMCP("nexus-scifi-controller")`:

| Category | MCP Tool | Description |
| :--- | :--- | :--- |
| **HUD & Telemetry** | `get_dashboard_state` | Live CPU, RAM, Disk, Battery, Network I/O, audio, brightness, and HUD state |
| | `set_hud_theme` | Switch theme: `obsidian_neural`, `crimson_kernel`, `cyber_cyan`, `amber_breaker` |
| | `switch_hud_tab` | Navigate tabs: `command`, `topology`, `processes`, `terminal`, `mcp` |
| | `send_hud_alert` | Display a tactical alert banner inside the HUD |
| | `launch_dashboard_gui` | Spawn the PySide6 dashboard if not already open |
| **Audio & Media** | `set_computer_volume` | Set Windows master volume (`0–100`) and sync HUD slider |
| | `set_computer_mute` | Mute/unmute master speakers and sync HUD toggle |
| | `media_control` | Trigger `play_pause`, `next`, `prev`, `stop`, `vol_up`, `vol_down` |
| **Display & Optics** | `set_screen_brightness` | Adjust primary monitor brightness (`0–100`) and sync HUD slider |
| | `capture_screenshot` | Save full-screen PNG to `data/captures/` and preview in HUD |
| **Processes & Windows** | `list_running_processes` | Query top/filtered processes sorted by `cpu` or `memory` |
| | `terminate_process` | Terminate a process by PID (blocks critical kernel PIDs `0`, `4`) |
| | `list_open_windows` | List visible desktop windows and screen geometry |
| | `control_desktop_window` | `focus`, `minimize`, `maximize`, `restore`, or `close` a window by title |
| **Apps, Clipboard & Shell** | `launch_application` | Launch aliases (`notepad`, `calc`, `explorer`, `terminal`, `taskmgr`, `settings`, `edge`, `chrome`), paths, or URLs |
| | `read_clipboard` / `write_clipboard` | Read or write the Windows system clipboard |
| | `execute_powershell` | Execute a PowerShell command with timeout protection and capture output |
| **Power Protocols** | `system_power_action` | `lock`, `cancel_shutdown`, or (`confirm=True`) `sleep`, `restart`, `shutdown` |

---

## Quick Start

### 1. Install Dependencies (Windows, Python 3.11+)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Launch the Dashboard GUI

```powershell
python main.py
```

- Opens **NEXUS-OS** (`form2.ui`) and starts the embedded FastMCP HTTP server at `http://127.0.0.1:8765/mcp`.
- Health check: `http://127.0.0.1:8765/health`
- Quick Command Bar (`Ctrl+K`): type `mute`, `screenshot`, `notepad`, `processes`, `topology`, `mcp`, `lock`, or a theme name.
- To edit the UI visually, open `form2.ui` directly in **Qt Designer**.

### 3. Connect Antigravity / Claude / Cursor via MCP

Add to your `mcp_config.json`:

```json
{
  "mcpServers": {
    "nexus-scifi-controller": {
      "command": "C:\\path\\to\\Archon-Vector-AI-harness\\.venv\\Scripts\\python.exe",
      "args": [
        "C:\\path\\to\\Archon-Vector-AI-harness\\main.py",
        "--stdio"
      ],
      "cwd": "C:\\path\\to\\Archon-Vector-AI-harness"
    }
  }
}
```
