"""Configuration and path constants for AgentFlow Studio backend."""

from __future__ import annotations

import os
from pathlib import Path
from pydantic import BaseModel

ROOT_DIR = Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT_DIR / "backend"
DATA_DIR = ROOT_DIR / "data"
AGENTFLOW_DATA_DIR = DATA_DIR / "agentflow"
AGENTFLOW_DATA_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = AGENTFLOW_DATA_DIR / "agentflow.db"
VAULT_KEY_PATH = AGENTFLOW_DATA_DIR / ".vault.key"
WORKFLOWS_DIR = ROOT_DIR / "workflows"
WORKFLOWS_DIR.mkdir(parents=True, exist_ok=True)
MCP_SERVERS_DIR = ROOT_DIR / "mcp_servers"
MCP_SERVERS_DIR.mkdir(parents=True, exist_ok=True)

BACKEND_HOST = os.getenv("AGENTFLOW_HOST", "127.0.0.1")
BACKEND_PORT = int(os.getenv("AGENTFLOW_PORT", "8000"))
NEXUS_MCP_URL = os.getenv("NEXUS_MCP_URL", "http://127.0.0.1:8765/mcp")


class RuntimeSafetySettings(BaseModel):
    max_execution_duration_sec: int = 300
    max_agent_iterations: int = 10
    python_timeout_sec: int = 10
    allow_file_writes_outside_workspace: bool = False
    require_approval_for_power_actions: bool = True
    default_llm_provider: str = "gemini"
    default_llm_model: str = "gemini-2.5-flash"
    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
