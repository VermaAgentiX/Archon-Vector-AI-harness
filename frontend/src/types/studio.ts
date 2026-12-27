export type NodeExecutionState =
  | 'IDLE'
  | 'QUEUED'
  | 'RUNNING'
  | 'WAITING'
  | 'COMPLETED'
  | 'FAILED'
  | 'RETRYING'
  | 'PAUSED'
  | 'CANCELLED'
  | 'SKIPPED'

export type NavSectionId =
  | 'command_center'
  | 'workflow_canvas'
  | 'agent_registry'
  | 'mcp_servers'
  | 'tool_registry'
  | 'model_hub'
  | 'prompt_lab'
  | 'memory_manager'
  | 'workflow_templates'
  | 'python_components'
  | 'live_execution'
  | 'execution_history'
  | 'logs_traces'
  | 'system_health'
  | 'saved_workflows'
  | 'recent_projects'
  | 'favorites'
  | 'configuration'
  | 'api_credentials'
  | 'runtime_settings'

export interface NodeCatalogItem {
  type: string
  label: string
  category: 'ai_llm' | 'agent' | 'mcp' | 'memory' | 'logic' | 'python' | 'io'
  description: string
  inputs: string[]
  outputs: string[]
  defaultConfig: Record<string, any>
}

export interface StudioNodeData extends Record<string, unknown> {
  label: string
  nodeType: string
  category: string
  description?: string
  config: Record<string, any>
  inputs: string[]
  outputs: string[]
  status: NodeExecutionState
  lastOutput?: any
  lastError?: string
  durationMs?: number
  tokens?: number
}

export interface WorkflowSummary {
  workflow_id: string
  name: string
  description: string
  version: number
  is_favorite: boolean
  tags: string[]
  node_count: number
  edge_count: number
  updated_at: string
  definition: {
    workflow_id: string
    name: string
    description: string
    version: number
    is_favorite: boolean
    tags: string[]
    nodes: any[]
    edges: any[]
  }
}

export interface RuntimeEvent {
  event_type: string
  timestamp: string
  workflow_id: string
  execution_id: string
  node_id: string
  payload: Record<string, any>
}

export interface McpToolDef {
  name: string
  description: string
  inputSchema: Record<string, any>
  server_id: string
  server_name: string
}

export interface McpServerInfo {
  server_id: string
  name: string
  transport: 'stdio' | 'streamable_http'
  command: string
  args: string[]
  cwd: string
  url: string
  auto_connect: boolean
  connected: boolean
  status: string
  last_error: string
  latency_ms: number
  last_checked: string
  tools: McpToolDef[]
  resources: any[]
  prompts: any[]
  tool_count: number
  call_count: number
}

export interface AgentInfo {
  agent_id: string
  name: string
  role: string
  description: string
  provider: string
  model: string
  system_prompt: string
  status: string
  total_runs: number
  avg_duration_ms: number
  temperature?: number
  max_tokens?: number
  max_iterations?: number
  timeout_sec?: number
  tools?: string[]
  mcp_servers?: string[]
  memory_mode?: string
  execution_policy?: string
}

export interface ExecutionSummary {
  execution_id: string
  workflow_id: string
  workflow_name: string
  status: string
  duration_ms: number
  total_tokens: number
  error_message: string
  started_at: string
  completed_at: string
}
