"""Modular LLM provider adapters for Gemini, OpenAI, Anthropic, Ollama, and OpenAI-compatible APIs."""

from __future__ import annotations

import json
import os
import time
from typing import Any

import httpx
from google import genai
from google.genai import types as genai_types
from openai import AsyncOpenAI
from anthropic import AsyncAnthropic

from backend.app.security.vault import vault


AVAILABLE_PROVIDERS: list[dict[str, Any]] = [
    {
        "id": "gemini",
        "name": "Google Gemini",
        "default_model": "gemini-2.5-flash",
        "models": ["gemini-2.5-flash", "gemini-2.5-pro", "gemini-2.0-flash"],
        "requires_key": "GEMINI_API_KEY",
    },
    {
        "id": "openai",
        "name": "OpenAI",
        "default_model": "gpt-4o-mini",
        "models": ["gpt-4o-mini", "gpt-4o", "o3-mini"],
        "requires_key": "OPENAI_API_KEY",
    },
    {
        "id": "anthropic",
        "name": "Anthropic Claude",
        "default_model": "claude-3-5-sonnet-latest",
        "models": ["claude-3-5-sonnet-latest", "claude-3-5-haiku-latest"],
        "requires_key": "ANTHROPIC_API_KEY",
    },
    {
        "id": "ollama",
        "name": "Ollama (Local)",
        "default_model": "llama3.2",
        "models": ["llama3.2", "qwen2.5-coder", "mistral"],
        "requires_key": None,
    },
    {
        "id": "openai_compatible",
        "name": "OpenAI-Compatible",
        "default_model": "gpt-4o-mini",
        "models": [],
        "requires_key": "OPENAI_COMPAT_API_KEY",
    },
]


async def discover_ollama_models(base_url: str | None = None) -> dict[str, Any]:
    url = (base_url or os.getenv("OLLAMA_BASE_URL") or "http://127.0.0.1:11434").rstrip("/")
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            r = await client.get(f"{url}/api/tags")
            if r.status_code != 200:
                return {"online": False, "models": [], "error": f"HTTP {r.status_code}"}
            data = r.json()
            models = [m.get("name") for m in data.get("models", []) if m.get("name")]
            return {"online": True, "models": models, "base_url": url}
    except Exception as exc:
        return {"online": False, "models": [], "error": str(exc), "base_url": url}


async def generate_llm_response(
    *,
    provider: str,
    model: str,
    messages: list[dict[str, Any]],
    system_prompt: str = "",
    temperature: float = 0.3,
    max_tokens: int = 2048,
    tools: list[dict[str, Any]] | None = None,
    json_schema: dict[str, Any] | None = None,
    base_url: str | None = None,
) -> dict[str, Any]:
    """Unified async LLM completion / tool-calling invocation."""
    prov = (provider or "gemini").lower().strip()
    t0 = time.perf_counter()

    if prov == "gemini":
        api_key = vault.get_secret("GEMINI_API_KEY")
        if not api_key:
            return {
                "ok": False,
                "provider": prov,
                "model": model,
                "error": "GEMINI_API_KEY is not configured. Add it in Settings -> API Credentials or set GEMINI_API_KEY env var.",
            }
        try:
            client = genai.Client(api_key=api_key)
            contents: list[genai_types.Content] = []
            for m in messages:
                role = "model" if m.get("role") == "assistant" else "user"
                parts: list[genai_types.Part] = []
                if m.get("content"):
                    parts.append(genai_types.Part.from_text(text=str(m["content"])))
                if m.get("tool_calls"):
                    for tc in m["tool_calls"]:
                        parts.append(
                            genai_types.Part.from_function_call(
                                name=tc["name"],
                                args=tc.get("arguments", {}),
                            )
                        )
                if m.get("tool_response"):
                    tr = m["tool_response"]
                    parts.append(
                        genai_types.Part.from_function_response(
                            name=tr["name"],
                            response={"result": tr["output"]},
                        )
                    )
                if parts:
                    contents.append(genai_types.Content(role=role, parts=parts))

            tool_decls = None
            if tools:
                decls = [
                    genai_types.FunctionDeclaration(
                        name=t["name"],
                        description=t.get("description", ""),
                        parameters_json_schema=t.get("inputSchema") or {"type": "object", "properties": {}},
                    )
                    for t in tools
                ]
                tool_decls = [genai_types.Tool(function_declarations=decls)]

            cfg_kwargs: dict[str, Any] = {
                "temperature": temperature,
                "max_output_tokens": max_tokens,
            }
            if system_prompt:
                cfg_kwargs["system_instruction"] = system_prompt
            if tool_decls:
                cfg_kwargs["tools"] = tool_decls
            if json_schema:
                cfg_kwargs["response_mime_type"] = "application/json"
                cfg_kwargs["response_json_schema"] = json_schema

            resp = await client.aio.models.generate_content(
                model=model or "gemini-2.5-flash",
                contents=contents,
                config=genai_types.GenerateContentConfig(**cfg_kwargs),
            )
            tool_calls: list[dict[str, Any]] = []
            text_parts: list[str] = []
            for cand in getattr(resp, "candidates", []) or []:
                for part in getattr(getattr(cand, "content", None), "parts", []) or []:
                    if getattr(part, "function_call", None):
                        fc = part.function_call
                        tool_calls.append({"name": fc.name, "arguments": dict(fc.args or {})})
                    elif getattr(part, "text", None):
                        text_parts.append(part.text)
            usage = getattr(resp, "usage_metadata", None)
            total_tokens = int(getattr(usage, "total_token_count", 0) or 0)
            return {
                "ok": True,
                "provider": prov,
                "model": model or "gemini-2.5-flash",
                "text": "\n".join(text_parts).strip() or (getattr(resp, "text", "") or ""),
                "tool_calls": tool_calls,
                "tokens": total_tokens,
                "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
            }
        except Exception as exc:
            return {"ok": False, "provider": prov, "model": model, "error": f"{type(exc).__name__}: {exc}"}

    if prov in ("openai", "openai_compatible"):
        key_name = "OPENAI_API_KEY" if prov == "openai" else "OPENAI_COMPAT_API_KEY"
        api_key = vault.get_secret(key_name)
        resolved_base = base_url or (vault.get_secret("OPENAI_COMPAT_BASE_URL") if prov == "openai_compatible" else None)
        if not api_key and prov == "openai":
            return {
                "ok": False,
                "provider": prov,
                "model": model,
                "error": "OPENAI_API_KEY is not configured. Add it in Settings -> API Credentials.",
            }
        try:
            client = AsyncOpenAI(api_key=api_key or "not-required", base_url=resolved_base or None)
            oai_msgs: list[dict[str, Any]] = []
            if system_prompt:
                oai_msgs.append({"role": "system", "content": system_prompt})
            for m in messages:
                oai_msgs.append({"role": m.get("role", "user"), "content": str(m.get("content", ""))})
            kwargs: dict[str, Any] = {
                "model": model or "gpt-4o-mini",
                "messages": oai_msgs,
                "temperature": temperature,
                "max_tokens": max_tokens,
            }
            if tools:
                kwargs["tools"] = [
                    {
                        "type": "function",
                        "function": {
                            "name": t["name"],
                            "description": t.get("description", ""),
                            "parameters": t.get("inputSchema") or {"type": "object", "properties": {}},
                        },
                    }
                    for t in tools
                ]
            if json_schema:
                kwargs["response_format"] = {"type": "json_object"}
            resp = await client.chat.completions.create(**kwargs)
            choice = resp.choices[0].message
            tool_calls = []
            if choice.tool_calls:
                for tc in choice.tool_calls:
                    try:
                        args = json.loads(tc.function.arguments or "{}")
                    except Exception:
                        args = {}
                    tool_calls.append({"name": tc.function.name, "arguments": args})
            total_tokens = int(getattr(resp.usage, "total_tokens", 0) or 0)
            return {
                "ok": True,
                "provider": prov,
                "model": model,
                "text": choice.content or "",
                "tool_calls": tool_calls,
                "tokens": total_tokens,
                "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
            }
        except Exception as exc:
            return {"ok": False, "provider": prov, "model": model, "error": f"{type(exc).__name__}: {exc}"}

    if prov == "anthropic":
        api_key = vault.get_secret("ANTHROPIC_API_KEY")
        if not api_key:
            return {
                "ok": False,
                "provider": prov,
                "model": model,
                "error": "ANTHROPIC_API_KEY is not configured. Add it in Settings -> API Credentials.",
            }
        try:
            client = AsyncAnthropic(api_key=api_key)
            ant_msgs = [
                {"role": "assistant" if m.get("role") == "assistant" else "user", "content": str(m.get("content", ""))}
                for m in messages
            ]
            kwargs: dict[str, Any] = {
                "model": model or "claude-3-5-sonnet-latest",
                "messages": ant_msgs,
                "max_tokens": max_tokens,
                "temperature": temperature,
            }
            if system_prompt:
                kwargs["system"] = system_prompt
            if tools:
                kwargs["tools"] = [
                    {
                        "name": t["name"],
                        "description": t.get("description", ""),
                        "input_schema": t.get("inputSchema") or {"type": "object", "properties": {}},
                    }
                    for t in tools
                ]
            resp = await client.messages.create(**kwargs)
            text_parts = []
            tool_calls = []
            for block in resp.content:
                if block.type == "text":
                    text_parts.append(block.text)
                elif block.type == "tool_use":
                    tool_calls.append({"name": block.name, "arguments": dict(block.input or {})})
            tokens = int((resp.usage.input_tokens or 0) + (resp.usage.output_tokens or 0))
            return {
                "ok": True,
                "provider": prov,
                "model": model,
                "text": "\n".join(text_parts),
                "tool_calls": tool_calls,
                "tokens": tokens,
                "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
            }
        except Exception as exc:
            return {"ok": False, "provider": prov, "model": model, "error": f"{type(exc).__name__}: {exc}"}

    if prov == "ollama":
        url = (base_url or os.getenv("OLLAMA_BASE_URL") or "http://127.0.0.1:11434").rstrip("/")
        try:
            ol_msgs = []
            if system_prompt:
                ol_msgs.append({"role": "system", "content": system_prompt})
            for m in messages:
                ol_msgs.append({"role": m.get("role", "user"), "content": str(m.get("content", ""))})
            payload: dict[str, Any] = {
                "model": model or "llama3.2",
                "messages": ol_msgs,
                "stream": False,
                "options": {"temperature": temperature, "num_predict": max_tokens},
            }
            if tools:
                payload["tools"] = [
                    {
                        "type": "function",
                        "function": {
                            "name": t["name"],
                            "description": t.get("description", ""),
                            "parameters": t.get("inputSchema") or {"type": "object", "properties": {}},
                        },
                    }
                    for t in tools
                ]
            async with httpx.AsyncClient(timeout=60.0) as client:
                r = await client.post(f"{url}/api/chat", json=payload)
                r.raise_for_status()
                data = r.json()
            msg = data.get("message", {})
            tool_calls = []
            for tc in msg.get("tool_calls", []) or []:
                fn = tc.get("function", {})
                tool_calls.append({"name": fn.get("name", ""), "arguments": fn.get("arguments", {})})
            tokens = int(data.get("prompt_eval_count", 0) or 0) + int(data.get("eval_count", 0) or 0)
            return {
                "ok": True,
                "provider": prov,
                "model": model or "llama3.2",
                "text": msg.get("content", ""),
                "tool_calls": tool_calls,
                "tokens": tokens,
                "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
            }
        except Exception as exc:
            return {"ok": False, "provider": prov, "model": model, "error": f"Ollama unreachable ({url}): {exc}"}

    return {"ok": False, "provider": prov, "model": model, "error": f"Unsupported LLM provider '{prov}'"}
