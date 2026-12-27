"""Workspace Tools FastMCP Server (STDIO) for AgentFlow Studio."""

from __future__ import annotations

import datetime
import json
import os
import platform
from pathlib import Path
from typing import Any

import httpx
import psutil
from fastmcp import FastMCP

WORKSPACE_ROOT = Path(__file__).resolve().parents[1]

mcp = FastMCP("workspace-tools")


@mcp.tool()
def get_host_telemetry() -> dict[str, Any]:
    """Return real-time CPU, memory, disk, and OS telemetry of the local workstation."""
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage(os.path.splitdrive(str(WORKSPACE_ROOT))[0] + "\\")
    return {
        "hostname": platform.node(),
        "os": f"{platform.system()} {platform.release()}",
        "cpu_percent": psutil.cpu_percent(interval=0.1),
        "ram_percent": mem.percent,
        "ram_used_gb": round(mem.used / (1024**3), 2),
        "ram_total_gb": round(mem.total / (1024**3), 2),
        "disk_percent": disk.percent,
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }


@mcp.tool()
def list_workspace_files(relative_dir: str = "", limit: int = 50) -> dict[str, Any]:
    """List files inside the AgentFlow workspace safely (prevents path traversal)."""
    target = (WORKSPACE_ROOT / relative_dir).resolve()
    if WORKSPACE_ROOT.resolve() not in target.parents and target != WORKSPACE_ROOT.resolve():
        return {"ok": False, "error": "Access outside workspace root is denied."}
    if not target.exists():
        return {"ok": False, "error": f"Path not found: {relative_dir}"}
    items = []
    for p in sorted(target.iterdir()):
        if p.name.startswith(".") or p.name in ("node_modules", "__pycache__", ".venv"):
            continue
        items.append({"name": p.name, "is_dir": p.is_dir(), "size": p.stat().st_size if p.is_file() else 0})
        if len(items) >= limit:
            break
    return {"ok": True, "directory": str(target.relative_to(WORKSPACE_ROOT)), "items": items}


@mcp.tool()
def read_workspace_file(relative_path: str, max_chars: int = 4000) -> dict[str, Any]:
    """Read a text file inside the workspace safely."""
    target = (WORKSPACE_ROOT / relative_path).resolve()
    if WORKSPACE_ROOT.resolve() not in target.parents:
        return {"ok": False, "error": "Access outside workspace root is denied."}
    if not target.is_file():
        return {"ok": False, "error": f"File not found: {relative_path}"}
    text = target.read_text(encoding="utf-8", errors="replace")[:max_chars]
    return {"ok": True, "path": relative_path, "content": text}


@mcp.tool()
def transform_json(json_text: str, extract_key: str = "") -> dict[str, Any]:
    """Parse JSON text and optionally extract a dot-delimited key path."""
    data = json.loads(json_text)
    if extract_key:
        cur = data
        for part in extract_key.split("."):
            if isinstance(cur, dict) and part in cur:
                cur = cur[part]
            else:
                return {"ok": False, "error": f"Key '{extract_key}' not found"}
        return {"ok": True, "value": cur}
    return {"ok": True, "parsed": data}


@mcp.tool()
async def fetch_http_json(url: str) -> dict[str, Any]:
    """Fetch a public HTTP/HTTPS JSON endpoint safely with a 10s timeout."""
    if not url.startswith(("http://", "https://")):
        return {"ok": False, "error": "Only http:// and https:// URLs are allowed."}
    async with httpx.AsyncClient(timeout=10.0) as client:
        r = await client.get(url)
        try:
            body = r.json()
        except Exception:
            body = r.text[:2000]
        return {"ok": r.status_code < 400, "status_code": r.status_code, "data": body}


if __name__ == "__main__":
    mcp.run(transport="stdio", show_banner=False)
