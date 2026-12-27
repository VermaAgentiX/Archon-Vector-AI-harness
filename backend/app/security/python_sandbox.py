"""Isolated RestrictedPython worker execution outside the main FastAPI process."""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path
from typing import Any

# Standalone worker script executed in a separate subprocess with RestrictedPython
_WORKER_SCRIPT = r'''
import json
import math
import datetime
import re
import sys
from RestrictedPython import compile_restricted, safe_globals, limited_builtins, utility_builtins
from RestrictedPython.Guards import safer_getattr, guarded_iter_unpack_sequence

SAFE_MODULES = {
    "math": math,
    "json": json,
    "datetime": datetime,
    "re": re,
}

def _safe_import(name, globals=None, locals=None, fromlist=(), level=0):
    if name in SAFE_MODULES:
        return SAFE_MODULES[name]
    raise ImportError(f"Module '{name}' is blocked in restricted Python sandbox.")

def _getitem(obj, key):
    return obj[key]

def _getiter(obj):
    return iter(obj)

def _write(obj):
    return obj

def main():
    raw = sys.stdin.read()
    payload = json.loads(raw)
    code = payload.get("code", "")
    inputs = payload.get("inputs", {})
    fn_name = payload.get("fn_name", "run")

    byte_code = compile_restricted(code, filename="<agentflow_user_node>", mode="exec")

    env = dict(safe_globals)
    env["_getattr_"] = safer_getattr
    env["_getitem_"] = _getitem
    env["_getiter_"] = _getiter
    env["_iter_unpack_sequence_"] = guarded_iter_unpack_sequence
    env["_write_"] = _write
    env["__builtins__"] = {
        **limited_builtins,
        **utility_builtins,
        "__import__": _safe_import,
        "dict": dict,
        "list": list,
        "set": set,
        "tuple": tuple,
        "len": len,
        "min": min,
        "max": max,
        "sum": sum,
        "sorted": sorted,
        "enumerate": enumerate,
        "zip": zip,
        "round": round,
        "abs": abs,
        "str": str,
        "int": int,
        "float": float,
        "bool": bool,
        "any": any,
        "all": all,
    }
    env["inputs"] = inputs
    env["result"] = None

    exec(byte_code, env, env)
    if fn_name in env and callable(env[fn_name]):
        out = env[fn_name](inputs)
    else:
        out = env.get("result")

    print(json.dumps({"ok": True, "output": out}, default=str))

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(json.dumps({"ok": False, "error": f"{type(exc).__name__}: {exc}"}))
        sys.exit(0)
'''


async def execute_restricted_python(
    code: str,
    inputs: dict[str, Any] | None = None,
    fn_name: str = "run",
    timeout_sec: int = 10,
) -> dict[str, Any]:
    """Execute user Python code in a separate subprocess using RestrictedPython."""
    if not code.strip():
        return {"ok": False, "error": "Python code is empty"}

    payload = json.dumps({"code": code, "inputs": inputs or {}, "fn_name": fn_name}, default=str)
    proc = await asyncio.create_subprocess_exec(
        sys.executable,
        "-c",
        _WORKER_SCRIPT,
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    try:
        stdout_b, stderr_b = await asyncio.wait_for(
            proc.communicate(input=payload.encode("utf-8")),
            timeout=max(1, min(60, int(timeout_sec))),
        )
    except asyncio.TimeoutError:
        proc.kill()
        await proc.wait()
        return {"ok": False, "error": f"Python execution timed out after {timeout_sec}s"}

    stdout_s = stdout_b.decode("utf-8", errors="replace").strip()
    stderr_s = stderr_b.decode("utf-8", errors="replace").strip()
    if not stdout_s:
        return {"ok": False, "error": stderr_s or "No output from Python sandbox"}
    try:
        return json.loads(stdout_s.splitlines()[-1])
    except json.JSONDecodeError:
        return {"ok": False, "error": f"Invalid sandbox output: {stdout_s[:400]}"}
