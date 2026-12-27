"""Pydantic schemas for workflows, nodes, edges, executions, agents, and MCP."""

from __future__ import annotations

from enum import Enum
from typing import Any
from pydantic import BaseModel, Field


class NodeExecutionState(str, Enum):
    IDLE = "IDLE"
    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    WAITING = "WAITING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    RETRYING = "RETRYING"
    PAUSED = "PAUSED"
    CANCELLED = "CANCELLED"


class WorkflowNodeSchema(BaseModel):
    id: str
    type: str
    label: str = ""
    category: str = "general"
    position: dict[str, float] = Field(default_factory=lambda: {"x": 0.0, "y": 0.0})
    config: dict[str, Any] = Field(default_factory=dict)
    inputs: list[str] = Field(default_factory=lambda: ["input"])
    outputs: list[str] = Field(default_factory=lambda: ["output"])


class WorkflowEdgeSchema(BaseModel):
    id: str = ""
    source: str
    target: str
    sourceHandle: str | None = None
    targetHandle: str | None = None
    condition: str | None = None
    label: str | None = None


class WorkflowDefinition(BaseModel):
    workflow_id: str
    name: str = "Untitled Workflow"
    description: str = ""
    version: int = 1
    is_favorite: bool = False
    tags: list[str] = Field(default_factory=list)
    nodes: list[WorkflowNodeSchema] = Field(default_factory=list)
    edges: list[WorkflowEdgeSchema] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)


class ExecutionStartRequest(BaseModel):
    workflow_id: str | None = None
    workflow: WorkflowDefinition | None = None
    inputs: dict[str, Any] = Field(default_factory=dict)
    debug_mode: bool = False
    max_duration_sec: int | None = None


class ApprovalDecisionRequest(BaseModel):
    node_id: str
    approved: bool
    comment: str = ""


class AgentDefinitionSchema(BaseModel):
    agent_id: str | None = None
    name: str
    role: str = "Autonomous Agent"
    description: str = ""
    provider: str = "gemini"
    model: str = "gemini-2.5-flash"
    system_prompt: str = "You are a precise autonomous engineering agent."
    temperature: float = 0.3
    max_tokens: int = 2048
    max_iterations: int = 6
    timeout_sec: int = 90
    tools: list[str] = Field(default_factory=list)
    mcp_servers: list[str] = Field(default_factory=list)
    memory_mode: str = "conversation"
    execution_policy: str = "balanced"


class McpServerCreateSchema(BaseModel):
    server_id: str | None = None
    name: str
    transport: str = "stdio"  # "stdio" | "streamable_http"
    command: str = ""
    args: list[str] = Field(default_factory=list)
    env: dict[str, str] = Field(default_factory=dict)
    cwd: str = ""
    url: str = ""
    headers: dict[str, str] = Field(default_factory=dict)
    auto_connect: bool = False


class McpJsonImportSchema(BaseModel):
    mcpServers: dict[str, dict[str, Any]]


class McpToolCallSchema(BaseModel):
    tool_name: str
    arguments: dict[str, Any] = Field(default_factory=dict)


class PromptTestSchema(BaseModel):
    name: str = "Ad-hoc Prompt"
    system_prompt: str = ""
    user_prompt: str = ""
    variables: dict[str, Any] = Field(default_factory=dict)
    provider: str = "gemini"
    model: str = "gemini-2.5-flash"
    temperature: float = 0.4
    max_tokens: int = 1024
    save_version: bool = False


class CredentialUpsertSchema(BaseModel):
    provider: str
    key_name: str
    value: str


class PythonComponentSchema(BaseModel):
    component_id: str | None = None
    name: str
    description: str = ""
    code: str
    input_schema: dict[str, Any] = Field(default_factory=dict)
