"""NEXUS-OS main entrypoint: Windows system control logic, FastMCP server, and GUI launcher."""

from __future__ import annotations

import asyncio
import ctypes
import datetime
import os
import platform
import socket
import subprocess
import sys
import threading
import time
import webbrowser
from pathlib import Path
from typing import Any

import comtypes
import httpx
import psutil
import pyautogui
import pygetwindow as gw
import pyperclip
import screen_brightness_control as sbc
import uvicorn
from fastmcp import FastMCP
from pycaw.pycaw import AudioUtilities
from starlette.requests import Request
from starlette.responses import JSONResponse

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
CAPTURES_DIR = DATA_DIR / "captures"
CAPTURES_DIR.mkdir(parents=True, exist_ok=True)

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8765
AGENTFLOW_PORT = int(os.getenv("AGENTFLOW_PORT", "8000"))
AGENTFLOW_URL = os.getenv("AGENTFLOW_URL", f"http://{DEFAULT_HOST}:{AGENTFLOW_PORT}").rstrip("/")
VALID_THEMES = {"obsidian_neural", "crimson_kernel", "cyber_cyan", "amber_breaker"}
VALID_TABS = {"command", "topology", "processes", "terminal", "automation", "mcp", "agentflow", "studio", "archon"}

APP_ALIASES: dict[str, list[str]] = {
    "notepad": ["notepad.exe"],
    "calc": ["calc.exe"],
    "calculator": ["calc.exe"],
    "explorer": ["explorer.exe"],
    "cmd": ["cmd.exe"],
    "powershell": ["powershell.exe"],
    "terminal": ["wt.exe"],
    "taskmgr": ["taskmgr.exe"],
    "task_manager": ["taskmgr.exe"],
    "paint": ["mspaint.exe"],
    "snip": ["SnippingTool.exe"],
    "settings": ["cmd.exe", "/c", "start", "ms-settings:"],
    "control": ["control.exe"],
    "edge": ["cmd.exe", "/c", "start", "msedge"],
    "chrome": ["cmd.exe", "/c", "start", "chrome"],
}


class SystemController:
    """Windows telemetry and computer control operations."""

    def __init__(self) -> None:
        self._prev_net = psutil.net_io_counters()
        self._prev_net_time = time.monotonic()

    @staticmethod
    def _get_local_ip() -> str:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.connect(("8.8.8.8", 80))
                return s.getsockname()[0]
        except OSError:
            return "127.0.0.1"

    def get_system_telemetry(self) -> dict[str, Any]:
        cpu_pct = psutil.cpu_percent(interval=None)
        cpu_cores = psutil.cpu_percent(interval=None, percpu=True)
        mem = psutil.virtual_memory()
        disk = psutil.disk_usage(os.path.splitdrive(os.getcwd())[0] + "\\")

        now = time.monotonic()
        net = psutil.net_io_counters()
        dt = max(0.1, now - self._prev_net_time)
        up_kbps = (net.bytes_sent - self._prev_net.bytes_sent) / dt / 1024.0
        down_kbps = (net.bytes_recv - self._prev_net.bytes_recv) / dt / 1024.0
        self._prev_net = net
        self._prev_net_time = now

        battery = psutil.sensors_battery()
        battery_info = (
            {"percent": round(battery.percent, 1), "plugged": bool(battery.power_plugged)}
            if battery
            else None
        )

        uptime_sec = int(time.time() - psutil.boot_time())
        hours, rem = divmod(uptime_sec, 3600)
        mins, secs = divmod(rem, 60)

        return {
            "hostname": socket.gethostname(),
            "os": f"{platform.system()} {platform.release()}",
            "local_ip": self._get_local_ip(),
            "uptime": f"{hours:02d}:{mins:02d}:{secs:02d}",
            "cpu_percent": round(cpu_pct, 1),
            "cpu_cores": [round(c, 1) for c in cpu_cores],
            "cpu_freq_mhz": round(psutil.cpu_freq().current, 0) if psutil.cpu_freq() else 0,
            "ram_percent": round(mem.percent, 1),
            "ram_used_gb": round(mem.used / (1024**3), 2),
            "ram_total_gb": round(mem.total / (1024**3), 2),
            "disk_percent": round(disk.percent, 1),
            "disk_used_gb": round(disk.used / (1024**3), 1),
            "disk_total_gb": round(disk.total / (1024**3), 1),
            "net_up_kbps": round(max(0.0, up_kbps), 1),
            "net_down_kbps": round(max(0.0, down_kbps), 1),
            "battery": battery_info,
            "process_count": len(psutil.pids()),
        }

    @staticmethod
    def _with_audio(fn):
        comtypes.CoInitialize()
        try:
            dev = AudioUtilities.GetSpeakers()
            return fn(dev.EndpointVolume)
        finally:
            comtypes.CoUninitialize()

    def get_audio_state(self) -> dict[str, Any]:
        try:
            return self._with_audio(
                lambda ep: {
                    "ok": True,
                    "volume": round(ep.GetMasterVolumeLevelScalar() * 100),
                    "muted": bool(ep.GetMute()),
                }
            )
        except Exception as exc:
            return {"ok": False, "volume": 0, "muted": False, "error": str(exc)}

    def set_volume(self, percent: int) -> dict[str, Any]:
        clamped = max(0, min(100, int(percent)))
        try:
            def _write(ep):
                ep.SetMasterVolumeLevelScalar(clamped / 100.0, None)
                return {"ok": True, "volume": clamped, "muted": bool(ep.GetMute())}

            return self._with_audio(_write)
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    def set_mute(self, muted: bool) -> dict[str, Any]:
        try:
            def _write(ep):
                ep.SetMute(1 if muted else 0, None)
                return {
                    "ok": True,
                    "muted": bool(ep.GetMute()),
                    "volume": round(ep.GetMasterVolumeLevelScalar() * 100),
                }

            return self._with_audio(_write)
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    @staticmethod
    def media_control(action: str) -> dict[str, Any]:
        key_map = {
            "play_pause": "playpause",
            "next": "nexttrack",
            "prev": "prevtrack",
            "stop": "stop",
            "vol_up": "volumeup",
            "vol_down": "volumedown",
        }
        key = key_map.get(action.lower().strip())
        if not key:
            return {"ok": False, "error": f"Unknown media action '{action}'. Valid: {list(key_map)}"}
        try:
            pyautogui.press(key)
            return {"ok": True, "action": action}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    @staticmethod
    def get_brightness() -> dict[str, Any]:
        try:
            vals = sbc.get_brightness()
            if vals:
                return {"ok": True, "brightness": int(vals[0]), "monitors": sbc.list_monitors()}
            return {"ok": False, "brightness": 50, "error": "No controllable monitors found"}
        except Exception as exc:
            return {"ok": False, "brightness": 50, "error": str(exc)}

    @staticmethod
    def set_brightness(percent: int) -> dict[str, Any]:
        clamped = max(0, min(100, int(percent)))
        try:
            sbc.set_brightness(clamped)
            return {"ok": True, "brightness": clamped}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    @staticmethod
    def list_processes(limit: int = 35, sort_by: str = "cpu", filter_text: str = "") -> list[dict[str, Any]]:
        rows: list[dict[str, Any]] = []
        q = filter_text.strip().lower()
        for proc in psutil.process_iter(["pid", "name", "cpu_percent", "memory_info", "status"]):
            try:
                info = proc.info
                name = info.get("name") or ""
                if q and q not in name.lower() and q not in str(info.get("pid")):
                    continue
                mem_mb = (info["memory_info"].rss / (1024 * 1024)) if info.get("memory_info") else 0.0
                rows.append(
                    {
                        "pid": info["pid"],
                        "name": name,
                        "cpu": round(info.get("cpu_percent") or 0.0, 1),
                        "memory_mb": round(mem_mb, 1),
                        "status": info.get("status") or "unknown",
                    }
                )
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        key_fn = (lambda r: r["memory_mb"]) if sort_by == "memory" else (lambda r: r["cpu"])
        rows.sort(key=key_fn, reverse=True)
        return rows[: max(1, min(200, int(limit)))]

    @staticmethod
    def kill_process(pid: int) -> dict[str, Any]:
        if pid in (0, 4):
            return {"ok": False, "error": "Refusing to terminate critical Windows kernel PID."}
        try:
            proc = psutil.Process(int(pid))
            name = proc.name()
            proc.terminate()
            proc.wait(timeout=3)
            return {"ok": True, "pid": pid, "name": name, "status": "terminated"}
        except psutil.NoSuchProcess:
            return {"ok": False, "error": f"PID {pid} not found"}
        except psutil.AccessDenied:
            return {"ok": False, "error": f"Access denied for PID {pid}"}
        except psutil.TimeoutExpired:
            try:
                psutil.Process(int(pid)).kill()
                return {"ok": True, "pid": pid, "status": "killed"}
            except Exception as exc:
                return {"ok": False, "error": str(exc)}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    @staticmethod
    def list_windows(filter_text: str = "") -> list[dict[str, Any]]:
        q = filter_text.strip().lower()
        results: list[dict[str, Any]] = []
        for win in gw.getAllWindows():
            title = (win.title or "").strip()
            if not title or (q and q not in title.lower()):
                continue
            results.append(
                {
                    "title": title,
                    "left": win.left,
                    "top": win.top,
                    "width": win.width,
                    "height": win.height,
                    "minimized": bool(win.isMinimized),
                    "maximized": bool(win.isMaximized),
                    "active": bool(win.isActive),
                }
            )
        return results[:50]

    @staticmethod
    def control_window(title_query: str, action: str) -> dict[str, Any]:
        q = title_query.strip().lower()
        if not q:
            return {"ok": False, "error": "title_query cannot be empty"}
        matches = [w for w in gw.getAllWindows() if w.title and q in w.title.lower()]
        if not matches:
            return {"ok": False, "error": f"No window matching '{title_query}'"}
        win = matches[0]
        act = action.lower().strip()
        try:
            if act == "focus":
                if win.isMinimized:
                    win.restore()
                win.activate()
            elif act == "minimize":
                win.minimize()
            elif act == "maximize":
                win.maximize()
            elif act == "restore":
                win.restore()
            elif act == "close":
                win.close()
            else:
                return {"ok": False, "error": f"Unknown action '{action}'. Use focus/minimize/maximize/restore/close."}
            return {"ok": True, "title": win.title, "action": act}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    @staticmethod
    def launch_app(target: str) -> dict[str, Any]:
        clean = target.strip()
        if not clean:
            return {"ok": False, "error": "Target cannot be empty"}
        if clean.startswith(("http://", "https://")):
            webbrowser.open(clean)
            return {"ok": True, "launched": clean, "kind": "url"}
        cmd = APP_ALIASES.get(clean.lower())
        try:
            if cmd:
                subprocess.Popen(cmd, shell=False)
            else:
                os.startfile(clean)  # type: ignore[attr-defined]
            return {"ok": True, "launched": clean, "kind": "app"}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    @staticmethod
    def take_screenshot(filename: str = "") -> dict[str, Any]:
        try:
            if not filename.strip():
                filename = f"nexus_capture_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            safe_name = Path(filename).name
            if not safe_name.lower().endswith(".png"):
                safe_name += ".png"
            out_path = CAPTURES_DIR / safe_name
            img = pyautogui.screenshot()
            img.save(out_path)
            return {"ok": True, "path": str(out_path), "width": img.width, "height": img.height}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    @staticmethod
    def get_clipboard() -> dict[str, Any]:
        try:
            text = pyperclip.paste()
            return {"ok": True, "text": text, "length": len(text)}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    @staticmethod
    def set_clipboard(text: str) -> dict[str, Any]:
        try:
            pyperclip.copy(text)
            return {"ok": True, "length": len(text)}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    @staticmethod
    def power_action(action: str, confirm: bool = False) -> dict[str, Any]:
        act = action.lower().strip()
        if act == "lock":
            ctypes.windll.user32.LockWorkStation()
            return {"ok": True, "action": "lock"}
        if act == "cancel_shutdown":
            subprocess.run(["shutdown", "/a"], check=False)
            return {"ok": True, "action": "cancel_shutdown"}
        if not confirm:
            return {"ok": False, "error": f"Power action '{act}' requires confirm=True as a safety guard."}
        if act == "sleep":
            subprocess.Popen(["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"])
            return {"ok": True, "action": "sleep"}
        if act == "shutdown":
            subprocess.Popen(["shutdown", "/s", "/t", "10"])
            return {"ok": True, "action": "shutdown", "delay_seconds": 10}
        if act == "restart":
            subprocess.Popen(["shutdown", "/r", "/t", "10"])
            return {"ok": True, "action": "restart", "delay_seconds": 10}
        return {"ok": False, "error": f"Unknown power action '{action}'"}

    @staticmethod
    def run_shell_command(command: str, timeout_sec: int = 15) -> dict[str, Any]:
        if not command.strip():
            return {"ok": False, "error": "Command cannot be empty"}
        try:
            proc = subprocess.run(
                ["powershell", "-NoProfile", "-Command", command],
                capture_output=True,
                text=True,
                timeout=max(1, min(60, int(timeout_sec))),
            )
            return {
                "ok": proc.returncode == 0,
                "returncode": proc.returncode,
                "stdout": proc.stdout.strip(),
                "stderr": proc.stderr.strip(),
            }
        except subprocess.TimeoutExpired:
            return {"ok": False, "error": f"Command timed out after {timeout_sec}s"}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}


class _HeadlessBridge:
    """Fallback bridge when FastMCP runs in --stdio without a running GUI."""

    def __init__(self) -> None:
        self.current_theme = "obsidian_neural"
        self.current_tab = "command"
        self.mcp_online = True
        self.mcp_port = DEFAULT_PORT
        self.total_mcp_calls = 0
        self.tool_counts: dict[str, int] = {}

    def record_mcp_call(self, tool_name: str, _summary: str = "") -> None:
        self.total_mcp_calls += 1
        self.tool_counts[tool_name] = self.tool_counts.get(tool_name, 0) + 1

    def snapshot(self) -> dict[str, Any]:
        return {
            "theme": self.current_theme,
            "tab": self.current_tab,
            "mcp_online": self.mcp_online,
            "mcp_port": self.mcp_port,
            "total_mcp_calls": self.total_mcp_calls,
            "tool_counts": dict(self.tool_counts),
        }


def _post_archon_event(
    stage: str,
    tool_name: str,
    params: dict[str, Any],
    result: Any = None,
    duration_ms: float = 0.0,
    error: str = "",
) -> None:
    """Forward live MCP tool activity to embedded AgentFlow Studio without blocking."""
    def _send() -> None:
        try:
            httpx.post(
                f"{AGENTFLOW_URL}/api/archon/mcp-event",
                json={
                    "source": "nexus-scifi-controller",
                    "stage": stage,
                    "tool_name": tool_name,
                    "params": params,
                    "result": result,
                    "duration_ms": duration_ms,
                    "error": error,
                },
                timeout=1.5,
            )
        except Exception:
            pass

    threading.Thread(target=_send, daemon=True, name="ArchonEventSync").start()


def execute_action(
    action: str, params: dict[str, Any], controller: SystemController, bridge: Any
) -> dict[str, Any]:
    """Dispatch an MCP or bridge action across system controls, HUD signals, and AgentFlow Studio."""
    if hasattr(bridge, "mcp_activity_updated"):
        bridge.mcp_activity_updated.emit("started", action, str(params)[:120], 0.0)
    _post_archon_event("started", action, params)
    t0 = time.perf_counter()
    res = _execute_action_core(action, params, controller, bridge)
    dur_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    ok = bool(res.get("ok", True))
    stage = "completed" if ok else "failed"
    summary = res.get("error", "") if not ok else str(res)[:120]
    if hasattr(bridge, "mcp_activity_updated"):
        bridge.mcp_activity_updated.emit(stage, action, summary, dur_ms)
    _post_archon_event(stage, action, params, result=res, duration_ms=dur_ms, error=res.get("error", ""))
    return res


def _execute_action_core(
    action: str, params: dict[str, Any], controller: SystemController, bridge: Any
) -> dict[str, Any]:
    """Inner action dispatcher."""
    if action == "get_dashboard_state":
        bridge.record_mcp_call("get_dashboard_state", "telemetry snapshot")
        return {
            "ok": True,
            "telemetry": controller.get_system_telemetry(),
            "audio": controller.get_audio_state(),
            "brightness": controller.get_brightness(),
            "hud": bridge.snapshot(),
        }

    if action == "set_hud_theme":
        theme_name = str(params.get("theme_name", "")).strip().lower()
        if theme_name not in VALID_THEMES:
            return {"ok": False, "error": f"Unknown theme '{theme_name}'. Valid: {sorted(VALID_THEMES)}"}
        bridge.current_theme = theme_name
        if hasattr(bridge, "theme_requested"):
            bridge.theme_requested.emit(theme_name)
        bridge.record_mcp_call("set_hud_theme", theme_name)
        return {"ok": True, "theme": theme_name}

    if action == "switch_hud_tab":
        tab_name = str(params.get("tab_name", "")).strip().lower()
        if tab_name not in VALID_TABS:
            return {"ok": False, "error": f"Unknown tab '{tab_name}'. Valid: {sorted(VALID_TABS)}"}
        bridge.current_tab = tab_name
        if hasattr(bridge, "tab_requested"):
            bridge.tab_requested.emit(tab_name)
        bridge.record_mcp_call("switch_hud_tab", tab_name)
        return {"ok": True, "tab": tab_name}

    if action == "send_hud_alert":
        title = str(params.get("title", "MCP ALERT"))
        message = str(params.get("message", ""))
        if hasattr(bridge, "alert_requested"):
            bridge.alert_requested.emit(title, message)
        bridge.record_mcp_call("send_hud_alert", f"{title}: {message}")
        return {"ok": True, "title": title, "message": message}

    if action == "set_computer_volume":
        pct = int(params.get("percent", 50))
        res = controller.set_volume(pct)
        if res.get("ok") and hasattr(bridge, "volume_synced"):
            bridge.volume_synced.emit(res["volume"], res["muted"])
        bridge.record_mcp_call("set_computer_volume", f"{pct}%")
        return res

    if action == "set_computer_mute":
        muted = bool(params.get("muted", False))
        res = controller.set_mute(muted)
        if res.get("ok") and hasattr(bridge, "volume_synced"):
            bridge.volume_synced.emit(res["volume"], res["muted"])
        bridge.record_mcp_call("set_computer_mute", str(muted))
        return res

    if action == "media_control":
        act = str(params.get("action", ""))
        res = controller.media_control(act)
        bridge.record_mcp_call("media_control", act)
        return res

    if action == "set_screen_brightness":
        pct = int(params.get("percent", 50))
        res = controller.set_brightness(pct)
        if res.get("ok") and hasattr(bridge, "brightness_synced"):
            bridge.brightness_synced.emit(res["brightness"])
        bridge.record_mcp_call("set_screen_brightness", f"{pct}%")
        return res

    if action == "list_running_processes":
        procs = controller.list_processes(
            limit=int(params.get("limit", 25)),
            sort_by=str(params.get("sort_by", "cpu")),
            filter_text=str(params.get("filter_text", "")),
        )
        bridge.record_mcp_call("list_running_processes", f"{len(procs)} items")
        return {"ok": True, "count": len(procs), "processes": procs}

    if action == "terminate_process":
        pid = int(params.get("pid", -1))
        res = controller.kill_process(pid)
        if res.get("ok") and hasattr(bridge, "processes_refresh_requested"):
            bridge.processes_refresh_requested.emit()
        bridge.record_mcp_call("terminate_process", f"PID {pid}")
        return res

    if action == "list_open_windows":
        wins = controller.list_windows(filter_text=str(params.get("filter_text", "")))
        bridge.record_mcp_call("list_open_windows", f"{len(wins)} windows")
        return {"ok": True, "count": len(wins), "windows": wins}

    if action == "control_desktop_window":
        tq = str(params.get("title_query", ""))
        act = str(params.get("action", ""))
        res = controller.control_window(tq, act)
        bridge.record_mcp_call("control_desktop_window", f"{act} '{tq}'")
        return res

    if action == "launch_application":
        target = str(params.get("target", ""))
        res = controller.launch_app(target)
        bridge.record_mcp_call("launch_application", target)
        return res

    if action == "capture_screenshot":
        filename = str(params.get("filename", ""))
        res = controller.take_screenshot(filename)
        if res.get("ok") and hasattr(bridge, "screenshot_captured"):
            bridge.screenshot_captured.emit(res["path"])
        bridge.record_mcp_call("capture_screenshot", res.get("path", "failed"))
        return res

    if action == "read_clipboard":
        res = controller.get_clipboard()
        bridge.record_mcp_call("read_clipboard", f"{res.get('length', 0)} chars")
        return res

    if action == "write_clipboard":
        text = str(params.get("text", ""))
        res = controller.set_clipboard(text)
        bridge.record_mcp_call("write_clipboard", f"{len(text)} chars")
        return res

    if action == "execute_powershell":
        cmd = str(params.get("command", ""))
        timeout = int(params.get("timeout_sec", 15))
        res = controller.run_shell_command(cmd, timeout)
        if hasattr(bridge, "command_executed"):
            out = res.get("stdout") or res.get("stderr") or res.get("error") or ""
            bridge.command_executed.emit(cmd, out)
        bridge.record_mcp_call("execute_powershell", cmd[:45])
        return res

    if action == "system_power_action":
        act = str(params.get("action", ""))
        confirm = bool(params.get("confirm", False))
        res = controller.power_action(act, confirm=confirm)
        bridge.record_mcp_call("system_power_action", f"{act} (confirm={confirm})")
        return res

    if action == "open_agentflow_studio":
        section = str(params.get("section", "workflow_canvas")).strip()
        bridge.current_tab = "agentflow"
        if hasattr(bridge, "tab_requested"):
            bridge.tab_requested.emit("agentflow")
        try:
            httpx.post(f"{AGENTFLOW_URL}/api/archon/navigate", params={"section": section}, timeout=2.0)
        except Exception:
            pass
        bridge.record_mcp_call("open_agentflow_studio", section)
        return {"ok": True, "tab": "agentflow", "section": section}

    if action == "list_agentflow_workflows":
        try:
            r = httpx.get(f"{AGENTFLOW_URL}/api/workflows", timeout=4.0)
            r.raise_for_status()
            wfs = [
                {"workflow_id": w["workflow_id"], "name": w["name"], "description": w.get("description", "")}
                for w in r.json().get("workflows", [])
            ]
            bridge.record_mcp_call("list_agentflow_workflows", f"{len(wfs)} workflows")
            return {"ok": True, "workflows": wfs}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    if action == "run_agentflow_workflow":
        wf_id = str(params.get("workflow_id", "")).strip()
        inputs = params.get("inputs") or {}
        if not wf_id:
            return {"ok": False, "error": "workflow_id is required"}
        if hasattr(bridge, "tab_requested"):
            bridge.tab_requested.emit("agentflow")
        try:
            httpx.post(f"{AGENTFLOW_URL}/api/archon/navigate", params={"section": "workflow_canvas"}, timeout=1.5)
            r = httpx.post(f"{AGENTFLOW_URL}/api/executions/start", json={"workflow_id": wf_id, "inputs": inputs}, timeout=5.0)
            r.raise_for_status()
            bridge.record_mcp_call("run_agentflow_workflow", wf_id)
            return {"ok": True, **r.json()}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    if action == "ask_archon":
        prompt = str(params.get("prompt", "")).strip()
        if not prompt:
            return {"ok": False, "error": "prompt cannot be empty"}
        if hasattr(bridge, "tab_requested"):
            bridge.tab_requested.emit("agentflow")
        try:
            r = httpx.post(f"{AGENTFLOW_URL}/api/archon/ask", json={"prompt": prompt}, timeout=8.0)
            r.raise_for_status()
            bridge.record_mcp_call("ask_archon", prompt[:45])
            return {"ok": True, **r.json()}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    return {"ok": False, "error": f"Unknown action '{action}'"}


def create_mcp_server(
    controller: SystemController | None = None,
    bridge: Any | None = None,
    proxy_url: str | None = None,
) -> FastMCP:
    """Create FastMCP instance bound to local SystemController or HTTP proxy to live GUI."""
    ctrl = controller if controller is not None else SystemController()
    active_bridge = bridge if bridge is not None else _HeadlessBridge()
    mcp = FastMCP("nexus-scifi-controller")

    def _dispatch(action: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        payload = params or {}
        if proxy_url:
            try:
                r = httpx.post(f"{proxy_url}/api/invoke", json={"action": action, "params": payload}, timeout=15.0)
                if r.status_code == 200:
                    return r.json()
            except Exception:
                pass
        return execute_action(action, payload, ctrl, active_bridge)

    @mcp.custom_route("/health", methods=["GET"])
    async def health_check(_request: Request) -> JSONResponse:
        return JSONResponse({"status": "ok", "bridge": active_bridge.snapshot()})

    @mcp.custom_route("/api/invoke", methods=["POST"])
    async def api_invoke(request: Request) -> JSONResponse:
        body = await request.json()
        res = execute_action(body.get("action", ""), body.get("params", {}) or {}, ctrl, active_bridge)
        return JSONResponse(res)

    @mcp.tool()
    def get_dashboard_state() -> dict[str, Any]:
        """Get live system telemetry, audio/brightness state, and HUD status."""
        return _dispatch("get_dashboard_state")

    @mcp.tool()
    def set_hud_theme(theme_name: str) -> dict[str, Any]:
        """Switch HUD theme: obsidian_neural, crimson_kernel, cyber_cyan, amber_breaker."""
        return _dispatch("set_hud_theme", {"theme_name": theme_name})

    @mcp.tool()
    def switch_hud_tab(tab_name: str) -> dict[str, Any]:
        """Switch dashboard view: command, topology, processes, terminal, mcp."""
        return _dispatch("switch_hud_tab", {"tab_name": tab_name})

    @mcp.tool()
    def send_hud_alert(title: str, message: str) -> dict[str, Any]:
        """Display a sci-fi tactical alert banner inside the NEXUS dashboard."""
        return _dispatch("send_hud_alert", {"title": title, "message": message})

    @mcp.tool()
    def set_computer_volume(percent: int) -> dict[str, Any]:
        """Set Windows master speaker volume (0-100) and update the HUD slider."""
        return _dispatch("set_computer_volume", {"percent": percent})

    @mcp.tool()
    def set_computer_mute(muted: bool) -> dict[str, Any]:
        """Mute or unmute Windows master audio and update the HUD toggle."""
        return _dispatch("set_computer_mute", {"muted": muted})

    @mcp.tool()
    def media_control(action: str) -> dict[str, Any]:
        """Trigger media key: play_pause, next, prev, stop, vol_up, vol_down."""
        return _dispatch("media_control", {"action": action})

    @mcp.tool()
    def set_screen_brightness(percent: int) -> dict[str, Any]:
        """Set primary display brightness (0-100) and update the HUD slider."""
        return _dispatch("set_screen_brightness", {"percent": percent})

    @mcp.tool()
    def list_running_processes(limit: int = 25, sort_by: str = "cpu", filter_text: str = "") -> dict[str, Any]:
        """List running processes sorted by 'cpu' or 'memory', optionally filtered."""
        return _dispatch("list_running_processes", {"limit": limit, "sort_by": sort_by, "filter_text": filter_text})

    @mcp.tool()
    def terminate_process(pid: int) -> dict[str, Any]:
        """Terminate a running process by PID."""
        return _dispatch("terminate_process", {"pid": pid})

    @mcp.tool()
    def list_open_windows(filter_text: str = "") -> dict[str, Any]:
        """List open desktop windows and their screen coordinates."""
        return _dispatch("list_open_windows", {"filter_text": filter_text})

    @mcp.tool()
    def control_desktop_window(title_query: str, action: str) -> dict[str, Any]:
        """Control a desktop window matching title_query: focus, minimize, maximize, restore, close."""
        return _dispatch("control_desktop_window", {"title_query": title_query, "action": action})

    @mcp.tool()
    def launch_application(target: str) -> dict[str, Any]:
        """Launch an app alias (notepad, calc, explorer, terminal, taskmgr, settings, edge, chrome), path, or URL."""
        return _dispatch("launch_application", {"target": target})

    @mcp.tool()
    def capture_screenshot(filename: str = "") -> dict[str, Any]:
        """Capture the screen to PNG inside data/captures/ and preview it in the HUD."""
        return _dispatch("capture_screenshot", {"filename": filename})

    @mcp.tool()
    def read_clipboard() -> dict[str, Any]:
        """Read text currently stored in the Windows clipboard."""
        return _dispatch("read_clipboard")

    @mcp.tool()
    def write_clipboard(text: str) -> dict[str, Any]:
        """Copy text to the Windows clipboard."""
        return _dispatch("write_clipboard", {"text": text})

    @mcp.tool()
    def execute_powershell(command: str, timeout_sec: int = 15) -> dict[str, Any]:
        """Execute a PowerShell command and return stdout, stderr, and returncode."""
        return _dispatch("execute_powershell", {"command": command, "timeout_sec": timeout_sec})

    @mcp.tool()
    def system_power_action(action: str, confirm: bool = False) -> dict[str, Any]:
        """Run Windows power action: lock, cancel_shutdown, or (with confirm=True) sleep, restart, shutdown."""
        return _dispatch("system_power_action", {"action": action, "confirm": confirm})

    @mcp.tool()
    def open_agentflow_studio(section: str = "workflow_canvas") -> dict[str, Any]:
        """Switch NEXUS-OS to the embedded AgentFlow Studio tab and open the requested section."""
        return _dispatch("open_agentflow_studio", {"section": section})

    @mcp.tool()
    def list_agentflow_workflows() -> dict[str, Any]:
        """List saved workflows inside AgentFlow Studio."""
        return _dispatch("list_agentflow_workflows")

    @mcp.tool()
    def run_agentflow_workflow(workflow_id: str, inputs: dict[str, Any] | None = None) -> dict[str, Any]:
        """Execute an AgentFlow Studio workflow and show live node/edge animations inside NEXUS-OS."""
        return _dispatch("run_agentflow_workflow", {"workflow_id": workflow_id, "inputs": inputs or {}})

    @mcp.tool()
    def ask_archon(prompt: str) -> dict[str, Any]:
        """Send a natural-language directive to ARCHON inside AgentFlow Studio to execute via MCP & LLMs."""
        return _dispatch("ask_archon", {"prompt": prompt})

    @mcp.tool()
    def launch_dashboard_gui() -> dict[str, Any]:
        """Launch the NEXUS PySide6 Dashboard GUI if not already running."""
        if proxy_url:
            try:
                if httpx.get(f"{proxy_url}/health", timeout=1.0).status_code == 200:
                    return {"ok": True, "status": "already_running", "url": f"{proxy_url}/mcp"}
            except Exception:
                pass
        subprocess.Popen([sys.executable, str(BASE_DIR / "main.py")], cwd=str(BASE_DIR))
        return {"ok": True, "status": "launched", "script": str(BASE_DIR / "main.py")}

    return mcp


class EmbeddedMcpServer:
    """Runs FastMCP Streamable HTTP server inside a daemon thread."""

    def __init__(
        self,
        controller: SystemController,
        bridge: Any,
        host: str = DEFAULT_HOST,
        port: int = DEFAULT_PORT,
    ) -> None:
        self.bridge = bridge
        self.host = host
        self.port = port
        self.mcp = create_mcp_server(controller=controller, bridge=bridge)
        self._server: uvicorn.Server | None = None
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._thread = threading.Thread(target=self._run, daemon=True, name="FastMCP-Server")
        self._thread.start()

    def _run(self) -> None:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        app = self.mcp.http_app(transport="http")
        server = uvicorn.Server(
            uvicorn.Config(app, host=self.host, port=self.port, log_level="warning", access_log=False)
        )
        server.install_signal_handlers = lambda: None  # type: ignore[method-assign]
        self._server = server
        self.bridge.mcp_online = True
        self.bridge.mcp_port = self.port
        if hasattr(self.bridge, "log_event"):
            self.bridge.log_event.emit("FASTMCP", f"Uplink active at http://{self.host}:{self.port}/mcp")
        try:
            loop.run_until_complete(server.serve())
        except Exception as exc:
            self.bridge.mcp_online = False
            if hasattr(self.bridge, "log_event"):
                self.bridge.log_event.emit("ERROR", f"FastMCP server error: {exc}")
        finally:
            self.bridge.mcp_online = False
            loop.close()

    def stop(self) -> None:
        if self._server is not None:
            self._server.should_exit = True


class EmbeddedAgentFlowServer:
    """Runs AgentFlow Studio FastAPI + React Web UI inside NEXUS-OS on :8000."""

    def __init__(self, bridge: Any, host: str = DEFAULT_HOST, port: int = AGENTFLOW_PORT) -> None:
        self.bridge = bridge
        self.host = host
        self.port = port
        self._server: uvicorn.Server | None = None
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        # Skip if already running externally
        try:
            if httpx.get(f"http://{self.host}:{self.port}/health", timeout=0.6).status_code == 200:
                if hasattr(self.bridge, "log_event"):
                    self.bridge.log_event.emit("AGENTFLOW", f"Attached to live AgentFlow Studio at http://{self.host}:{self.port}")
                return
        except Exception:
            pass
        self._thread = threading.Thread(target=self._run, daemon=True, name="AgentFlow-Studio")
        self._thread.start()

    def _run(self) -> None:
        from backend.main import app as agentflow_app

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        server = uvicorn.Server(
            uvicorn.Config(agentflow_app, host=self.host, port=self.port, log_level="warning", access_log=False)
        )
        server.install_signal_handlers = lambda: None  # type: ignore[method-assign]
        self._server = server
        if hasattr(self.bridge, "log_event"):
            self.bridge.log_event.emit("AGENTFLOW", f"Embedded Studio online at http://{self.host}:{self.port}")
        try:
            loop.run_until_complete(server.serve())
        except Exception as exc:
            if hasattr(self.bridge, "log_event"):
                self.bridge.log_event.emit("ERROR", f"AgentFlow Studio server error: {exc}")
        finally:
            loop.close()

    def stop(self) -> None:
        if self._server is not None:
            self._server.should_exit = True


def main() -> int:
    if "--stdio" in sys.argv:
        mcp = create_mcp_server(proxy_url=f"http://{DEFAULT_HOST}:{DEFAULT_PORT}")
        mcp.run(transport="stdio", show_banner=False)
        return 0

    from PySide6.QtWidgets import QApplication
    from window1 import DashboardBridge, Window1

    app = QApplication.instance() or QApplication(sys.argv)
    controller = SystemController()
    bridge = DashboardBridge()
    mcp_server = EmbeddedMcpServer(controller, bridge, DEFAULT_HOST, DEFAULT_PORT)
    agentflow_server = EmbeddedAgentFlowServer(bridge, DEFAULT_HOST, AGENTFLOW_PORT)
    win = Window1(
        controller=controller,
        bridge=bridge,
        base_dir=BASE_DIR,
        mcp_server=mcp_server,
        agentflow_server=agentflow_server,
    )
    win.show()

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
