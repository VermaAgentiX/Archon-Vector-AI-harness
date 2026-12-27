async function request<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, {
    headers: { 'Content-Type': 'application/json', ...(init?.headers || {}) },
    ...init,
  })
  if (!res.ok) {
    const text = await res.text()
    let detail = text
    try {
      detail = JSON.parse(text).detail || text
    } catch {
      // ignore
    }
    throw new Error(detail || `HTTP ${res.status}`)
  }
  return res.json() as Promise<T>
}

export const api = {
  health: () => request<{ status: string; service: string }>('/health'),
  getNodeCatalog: () => request<{ nodes: any[]; count: number }>('/api/nodes/catalog'),
  getWorkflows: () => request<{ workflows: any[] }>('/api/workflows'),
  getTemplates: () => request<{ templates: any[] }>('/api/workflows/templates'),
  saveWorkflow: (wf: any) => request<{ ok: boolean; workflow: any }>('/api/workflows', { method: 'POST', body: JSON.stringify(wf) }),
  deleteWorkflow: (id: string) => request<{ ok: boolean }>(`/api/workflows/${id}`, { method: 'DELETE' }),
  toggleFavorite: (id: string) => request<{ ok: boolean; is_favorite: boolean }>(`/api/workflows/${id}/favorite`, { method: 'POST' }),
  validateWorkflow: (wf: any) => request<{ valid: boolean; errors: string[] }>('/api/workflows/validate', { method: 'POST', body: JSON.stringify(wf) }),

  startExecution: (payload: { workflow_id?: string; workflow?: any; inputs?: Record<string, any>; debug_mode?: boolean }) =>
    request<{ execution_id: string; workflow_id: string; status: string }>('/api/executions/start', { method: 'POST', body: JSON.stringify(payload) }),
  pauseExecution: (id: string) => request(`/api/executions/${id}/pause`, { method: 'POST' }),
  resumeExecution: (id: string) => request(`/api/executions/${id}/resume`, { method: 'POST' }),
  stepExecution: (id: string) => request(`/api/executions/${id}/step`, { method: 'POST' }),
  cancelExecution: (id: string) => request(`/api/executions/${id}/cancel`, { method: 'POST' }),
  approveNode: (id: string, node_id: string, approved: boolean, comment = '') =>
    request(`/api/executions/${id}/approve`, { method: 'POST', body: JSON.stringify({ node_id, approved, comment }) }),
  getExecutions: () => request<{ executions: any[] }>('/api/executions'),
  getExecutionDetail: (id: string) => request<any>(`/api/executions/${id}`),
  getRecentEvents: () => request<{ events: any[] }>('/api/executions/events/recent'),

  getMcpServers: () => request<{ servers: any[] }>('/api/mcp/servers'),
  saveMcpServer: (srv: any) => request<{ ok: boolean; server: any }>('/api/mcp/servers', { method: 'POST', body: JSON.stringify(srv) }),
  importMcpJson: (mcpServers: Record<string, any>) => request('/api/mcp/import', { method: 'POST', body: JSON.stringify({ mcpServers }) }),
  deleteMcpServer: (id: string) => request(`/api/mcp/servers/${id}`, { method: 'DELETE' }),
  connectMcpServer: (id: string) => request<{ ok: boolean; server: any }>(`/api/mcp/servers/${id}/connect`, { method: 'POST' }),
  disconnectMcpServer: (id: string) => request<{ ok: boolean; server: any }>(`/api/mcp/servers/${id}/disconnect`, { method: 'POST' }),
  getMcpTools: () => request<{ tools: any[]; count: number }>('/api/mcp/tools'),
  callMcpTool: (serverId: string, toolName: string, args: Record<string, any>) =>
    request<any>(`/api/mcp/servers/${serverId}/tools/call`, { method: 'POST', body: JSON.stringify({ tool_name: toolName, arguments: args }) }),
  getMcpTopology: () => request<any>('/api/mcp/topology'),

  getAgents: () => request<{ agents: any[] }>('/api/agents'),
  saveAgent: (agent: any) => request<{ ok: boolean; agent: any }>('/api/agents', { method: 'POST', body: JSON.stringify(agent) }),
  deleteAgent: (id: string) => request(`/api/agents/${id}`, { method: 'DELETE' }),
  testAgent: (id: string, prompt: string) => request<any>(`/api/agents/${id}/test`, { method: 'POST', body: JSON.stringify({ prompt }) }),

  getPrompts: () => request<{ prompts: any[]; versions: any[] }>('/api/prompts'),
  testPrompt: (payload: any) => request<any>('/api/prompts/test', { method: 'POST', body: JSON.stringify(payload) }),

  getMemory: (namespace?: string) => request<{ entries: any[] }>(`/api/memory${namespace ? `?namespace=${encodeURIComponent(namespace)}` : ''}`),
  searchMemory: (query: string) => request<{ matches: any[] }>(`/api/memory/search?query=${encodeURIComponent(query)}`),
  writeMemory: (payload: any) => request('/api/memory', { method: 'POST', body: JSON.stringify(payload) }),
  clearMemory: (namespace?: string) => request(`/api/memory${namespace ? `?namespace=${encodeURIComponent(namespace)}` : ''}`, { method: 'DELETE' }),

  getComponents: () => request<{ components: any[] }>('/api/components'),
  saveComponent: (payload: any) => request('/api/components', { method: 'POST', body: JSON.stringify(payload) }),
  testComponent: (code: string, inputs: Record<string, any>) =>
    request<any>('/api/components/test', { method: 'POST', body: JSON.stringify({ code, inputs }) }),

  getCredentials: () => request<{ credentials: any[] }>('/api/credentials'),
  saveCredential: (provider: string, key_name: string, value: string) =>
    request('/api/credentials', { method: 'POST', body: JSON.stringify({ provider, key_name, value }) }),
  deleteCredential: (key_name: string) => request(`/api/credentials/${key_name}`, { method: 'DELETE' }),
  getProviders: () => request<{ providers: any[]; ollama: any }>('/api/models/providers'),

  getSystemTelemetry: () => request<any>('/api/system/telemetry'),
  getRuntimeSettings: () => request<any>('/api/settings/runtime'),
  updateRuntimeSettings: (settings: any) => request('/api/settings/runtime', { method: 'POST', body: JSON.stringify(settings) }),

  askArchon: (prompt: string, provider?: string, model?: string) =>
    request<{ execution_id: string; workflow_id: string; status: string; workflow: any }>('/api/archon/ask', {
      method: 'POST',
      body: JSON.stringify({ prompt, provider, model }),
    }),
}
