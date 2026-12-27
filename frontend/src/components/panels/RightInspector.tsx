import Editor from '@monaco-editor/react'
import { useQuery } from '@tanstack/react-query'
import { Copy, Sliders, Trash2, X } from 'lucide-react'
import { useStudioStore } from '../../stores/studioStore'
import { api } from '../../services/api'

export function RightInspector() {
  const inspectorOpen = useStudioStore((s) => s.inspectorOpen)
  const setInspectorOpen = useStudioStore((s) => s.setInspectorOpen)
  const nodes = useStudioStore((s) => s.nodes)
  const edges = useStudioStore((s) => s.edges)
  const selectedNodeId = useStudioStore((s) => s.selectedNodeId)
  const updateNodeConfig = useStudioStore((s) => s.updateNodeConfig)
  const setNodes = useStudioStore((s) => s.setNodes)
  const setEdges = useStudioStore((s) => s.setEdges)
  const selectNode = useStudioStore((s) => s.selectNode)
  const pushHistory = useStudioStore((s) => s.pushHistory)

  const { data: mcpData } = useQuery({
    queryKey: ['mcp-servers'],
    queryFn: api.getMcpServers,
  })
  const servers = mcpData?.servers || []

  const node = nodes.find((n) => n.id === selectedNodeId)
  if (!inspectorOpen) return null

  if (!node) {
    return (
      <aside className="w-[310px] shrink-0 h-full bg-[#0B0F15] border-l border-[rgba(120,160,190,0.18)] p-4 flex flex-col justify-between">
        <div className="space-y-4">
          <div className="flex items-center justify-between border-b border-[rgba(120,160,190,0.14)] pb-2.5">
            <span className="font-mono text-[10px] tracking-[0.15em] text-[#8291A5] uppercase flex items-center gap-1.5">
              <Sliders className="w-3.5 h-3.5 text-[#00C8FF]" /> Graph State
            </span>
            <button onClick={() => setInspectorOpen(false)} className="text-[#8291A5] hover:text-[#E8F0F7] cursor-pointer">
              <X className="w-4 h-4" />
            </button>
          </div>
          <div className="grid grid-cols-2 gap-2">
            <div className="tech-card rounded p-2.5">
              <div className="font-mono text-[9px] text-[#8291A5]">NODES</div>
              <div className="font-mono text-lg font-semibold text-[#E8F0F7]">{nodes.length}</div>
            </div>
            <div className="tech-card rounded p-2.5">
              <div className="font-mono text-[9px] text-[#8291A5]">CONNECTIONS</div>
              <div className="font-mono text-lg font-semibold text-[#00C8FF]">{edges.length}</div>
            </div>
          </div>
          <div className="text-[11px] text-[#8291A5] leading-relaxed">
            Select any node on the canvas to configure its model, MCP tool bindings, Python code, memory, retry policy, or inspect live execution outputs.
          </div>
        </div>
        <div className="font-mono text-[10px] text-[#8291A5]/70 border-t border-[rgba(120,160,190,0.14)] pt-2.5">
          TIP: Right-click any node for quick duplicate/delete actions.
        </div>
      </aside>
    )
  }

  const d = node.data
  const cfg = d.config || {}
  const isAgent = d.category === 'agent'
  const isLlm = d.category === 'ai_llm'
  const isMcp = d.category === 'mcp'
  const isPython = d.nodeType === 'python_function' || d.nodeType === 'python_script' || d.nodeType === 'custom_tool'

  const activeMcpServer = servers.find((s: any) => s.server_id === cfg.server_id)
  const serverTools = activeMcpServer?.tools || []

  const handleDelete = () => {
    pushHistory()
    setNodes(nodes.filter((n) => n.id !== node.id))
    setEdges(edges.filter((e) => e.source !== node.id && e.target !== node.id))
    selectNode(null)
  }

  const handleDuplicate = () => {
    pushHistory()
    const copyId = `${d.nodeType}_${Date.now().toString(36).slice(-4)}`
    setNodes([
      ...nodes,
      {
        ...structuredClone(node),
        id: copyId,
        position: { x: node.position.x + 36, y: node.position.y + 36 },
        selected: false,
        data: { ...structuredClone(d), label: `${d.label} (Copy)`, status: 'IDLE' },
      },
    ])
  }

  return (
    <aside className="w-[335px] shrink-0 h-full bg-[#0B0F15] border-l border-[rgba(120,160,190,0.18)] flex flex-col overflow-hidden">
      {/* Header */}
      <div className="px-3.5 py-2.5 border-b border-[rgba(120,160,190,0.14)] flex items-center justify-between">
        <div className="min-w-0">
          <div className="font-mono text-[9px] text-[#00E5A8] uppercase tracking-widest">INSPECTOR // {d.category}</div>
          <div className="text-[13px] font-semibold text-[#E8F0F7] truncate">{d.label}</div>
        </div>
        <div className="flex items-center gap-1">
          <button onClick={handleDuplicate} title="Duplicate" className="p-1.5 rounded hover:bg-[#151C26] text-[#8291A5] hover:text-[#00C8FF] cursor-pointer">
            <Copy className="w-3.5 h-3.5" />
          </button>
          <button onClick={handleDelete} title="Delete" className="p-1.5 rounded hover:bg-[#151C26] text-[#8291A5] hover:text-[#FF4D67] cursor-pointer">
            <Trash2 className="w-3.5 h-3.5" />
          </button>
          <button onClick={() => setInspectorOpen(false)} className="p-1.5 rounded hover:bg-[#151C26] text-[#8291A5] hover:text-[#E8F0F7] cursor-pointer">
            <X className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>

      {/* Scrollable Configuration Form */}
      <div className="flex-1 overflow-y-auto p-3.5 space-y-4 text-[12px]">
        {/* Basic Metadata */}
        <div className="space-y-2">
          <label className="block font-mono text-[10px] text-[#8291A5] uppercase">Node Name</label>
          <input
            value={d.label}
            onChange={(e) => updateNodeConfig(node.id, {}, e.target.value)}
            className="w-full bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-2.5 py-1.5 text-[#E8F0F7] outline-none focus:border-[#00E5A8]/60"
          />
          <div className="flex items-center justify-between font-mono text-[10px] text-[#8291A5]">
            <span>TYPE: {d.nodeType}</span>
            <span>ID: {node.id}</span>
          </div>
        </div>

        {/* LLM / Agent Provider Settings */}
        {(isAgent || (isLlm && d.nodeType !== 'prompt_template' && d.nodeType !== 'json_parser')) && (
          <div className="space-y-2.5 pt-2 border-t border-[rgba(120,160,190,0.14)]">
            <div className="font-mono text-[10px] text-[#00C8FF] uppercase tracking-wider">Model Configuration</div>
            <div className="grid grid-cols-2 gap-2">
              <div>
                <label className="block font-mono text-[9px] text-[#8291A5] mb-1">PROVIDER</label>
                <select
                  value={cfg.provider || 'gemini'}
                  onChange={(e) => updateNodeConfig(node.id, { provider: e.target.value })}
                  className="w-full bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-2 py-1.5 font-mono text-[11px] text-[#E8F0F7]"
                >
                  <option value="gemini">gemini</option>
                  <option value="openai">openai</option>
                  <option value="anthropic">anthropic</option>
                  <option value="ollama">ollama</option>
                  <option value="openai_compatible">openai_compatible</option>
                </select>
              </div>
              <div>
                <label className="block font-mono text-[9px] text-[#8291A5] mb-1">MODEL</label>
                <input
                  value={cfg.model || 'gemini-2.5-flash'}
                  onChange={(e) => updateNodeConfig(node.id, { model: e.target.value })}
                  className="w-full bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-2 py-1.5 font-mono text-[11px] text-[#E8F0F7]"
                />
              </div>
            </div>

            <div className="grid grid-cols-2 gap-2">
              <div>
                <label className="block font-mono text-[9px] text-[#8291A5] mb-1">TEMPERATURE ({cfg.temperature ?? 0.3})</label>
                <input
                  type="range"
                  min={0}
                  max={1}
                  step={0.05}
                  value={cfg.temperature ?? 0.3}
                  onChange={(e) => updateNodeConfig(node.id, { temperature: parseFloat(e.target.value) })}
                  className="w-full accent-[#00E5A8]"
                />
              </div>
              <div>
                <label className="block font-mono text-[9px] text-[#8291A5] mb-1">MAX TOKENS</label>
                <input
                  type="number"
                  value={cfg.max_tokens ?? 2048}
                  onChange={(e) => updateNodeConfig(node.id, { max_tokens: parseInt(e.target.value || '1024', 10) })}
                  className="w-full bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-2 py-1 font-mono text-[11px] text-[#E8F0F7]"
                />
              </div>
            </div>

            <div>
              <label className="block font-mono text-[9px] text-[#8291A5] mb-1">SYSTEM INSTRUCTIONS</label>
              <textarea
                rows={3}
                value={cfg.system_prompt || ''}
                onChange={(e) => updateNodeConfig(node.id, { system_prompt: e.target.value })}
                className="w-full bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded p-2 text-[11px] text-[#E8F0F7] outline-none focus:border-[#00E5A8]/60"
              />
            </div>
          </div>
        )}

        {/* Agent Tool Permissions & Memory */}
        {isAgent && (
          <div className="space-y-2.5 pt-2 border-t border-[rgba(120,160,190,0.14)]">
            <div className="font-mono text-[10px] text-[#00E5A8] uppercase tracking-wider">Agent Autonomy & MCP Bus</div>
            <div>
              <label className="block font-mono text-[9px] text-[#8291A5] mb-1">ATTACHED MCP SERVERS</label>
              <div className="space-y-1">
                {servers.map((srv: any) => {
                  const selected = Array.isArray(cfg.mcp_servers) && cfg.mcp_servers.includes(srv.server_id)
                  return (
                    <label key={srv.server_id} className="flex items-center gap-2 bg-[#07090D] px-2 py-1 rounded border border-[rgba(120,160,190,0.14)] cursor-pointer">
                      <input
                        type="checkbox"
                        checked={selected}
                        onChange={(e) => {
                          const cur: string[] = Array.isArray(cfg.mcp_servers) ? cfg.mcp_servers : []
                          const next = e.target.checked ? [...cur, srv.server_id] : cur.filter((x) => x !== srv.server_id)
                          updateNodeConfig(node.id, { mcp_servers: next })
                        }}
                        className="accent-[#00E5A8]"
                      />
                      <span className="font-mono text-[10px] text-[#E8F0F7]">{srv.name}</span>
                      <span className={`ml-auto font-mono text-[9px] ${srv.connected ? 'text-[#00E5A8]' : 'text-[#8291A5]'}`}>
                        {srv.connected ? `${srv.tool_count} tools` : 'offline'}
                      </span>
                    </label>
                  )
                })}
              </div>
            </div>

            <div className="grid grid-cols-2 gap-2">
              <div>
                <label className="block font-mono text-[9px] text-[#8291A5] mb-1">MAX ITERATIONS</label>
                <input
                  type="number"
                  value={cfg.max_iterations ?? 5}
                  onChange={(e) => updateNodeConfig(node.id, { max_iterations: parseInt(e.target.value || '5', 10) })}
                  className="w-full bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-2 py-1 font-mono text-[11px] text-[#E8F0F7]"
                />
              </div>
              <div>
                <label className="block font-mono text-[9px] text-[#8291A5] mb-1">MEMORY NAMESPACE</label>
                <input
                  value={cfg.memory_namespace || 'default'}
                  onChange={(e) => updateNodeConfig(node.id, { memory_namespace: e.target.value })}
                  className="w-full bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-2 py-1 font-mono text-[11px] text-[#E8F0F7]"
                />
              </div>
            </div>
          </div>
        )}

        {/* MCP Server & Tool Config */}
        {isMcp && (
          <div className="space-y-2.5 pt-2 border-t border-[rgba(120,160,190,0.14)]">
            <div className="font-mono text-[10px] text-[#A78BFA] uppercase tracking-wider">FastMCP Binding</div>
            <div>
              <label className="block font-mono text-[9px] text-[#8291A5] mb-1">MCP SERVER</label>
              <select
                value={cfg.server_id || ''}
                onChange={(e) => updateNodeConfig(node.id, { server_id: e.target.value })}
                className="w-full bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-2 py-1.5 font-mono text-[11px] text-[#E8F0F7]"
              >
                {servers.map((s: any) => (
                  <option key={s.server_id} value={s.server_id}>
                    {s.name} ({s.connected ? 'connected' : 'disconnected'})
                  </option>
                ))}
              </select>
            </div>
            {(d.nodeType === 'mcp_tool' || d.nodeType === 'tool_execution') && (
              <div>
                <label className="block font-mono text-[9px] text-[#8291A5] mb-1">DISCOVERED TOOL</label>
                <select
                  value={cfg.tool_name || ''}
                  onChange={(e) => updateNodeConfig(node.id, { tool_name: e.target.value })}
                  className="w-full bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-2 py-1.5 font-mono text-[11px] text-[#E8F0F7]"
                >
                  <option value="">-- select tool --</option>
                  {serverTools.map((t: any) => (
                    <option key={t.name} value={t.name}>
                      {t.name}
                    </option>
                  ))}
                </select>
              </div>
            )}
          </div>
        )}

        {/* Prompt Template */}
        {d.nodeType === 'prompt_template' && (
          <div className="space-y-1.5 pt-2 border-t border-[rgba(120,160,190,0.14)]">
            <label className="block font-mono text-[10px] text-[#00C8FF] uppercase">Template ({'{{input}}'})</label>
            <textarea
              rows={5}
              value={cfg.template || ''}
              onChange={(e) => updateNodeConfig(node.id, { template: e.target.value })}
              className="w-full bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded p-2 font-mono text-[11px] text-[#E8F0F7]"
            />
          </div>
        )}

        {/* User / Text Input */}
        {(d.nodeType === 'user_input' || d.nodeType === 'text_input') && (
          <div className="space-y-1.5 pt-2 border-t border-[rgba(120,160,190,0.14)]">
            <label className="block font-mono text-[10px] text-[#00E5A8] uppercase">Input Text</label>
            <textarea
              rows={4}
              value={cfg.text || ''}
              onChange={(e) => updateNodeConfig(node.id, { text: e.target.value })}
              className="w-full bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded p-2 text-[11px] text-[#E8F0F7]"
            />
          </div>
        )}

        {/* Python Code Editor (Monaco) */}
        {isPython && (
          <div className="space-y-1.5 pt-2 border-t border-[rgba(120,160,190,0.14)]">
            <label className="block font-mono text-[10px] text-[#34D399] uppercase">RestrictedPython Code</label>
            <div className="h-44 border border-[rgba(120,160,190,0.2)] rounded overflow-hidden">
              <Editor
                height="100%"
                defaultLanguage="python"
                theme="vs-dark"
                value={cfg.code || ''}
                onChange={(val) => updateNodeConfig(node.id, { code: val || '' })}
                options={{ minimap: { enabled: false }, fontSize: 11, lineNumbers: 'off', scrollBeyondLastLine: false }}
              />
            </div>
          </div>
        )}

        {/* Retry & Timeout Policy */}
        <div className="space-y-2 pt-2 border-t border-[rgba(120,160,190,0.14)]">
          <div className="font-mono text-[10px] text-[#8291A5] uppercase">Execution Policy</div>
          <div className="grid grid-cols-2 gap-2">
            <div>
              <label className="block font-mono text-[9px] text-[#8291A5] mb-1">MAX RETRIES</label>
              <input
                type="number"
                min={0}
                max={5}
                value={cfg.max_retries ?? 0}
                onChange={(e) => updateNodeConfig(node.id, { max_retries: parseInt(e.target.value || '0', 10) })}
                className="w-full bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-2 py-1 font-mono text-[11px] text-[#E8F0F7]"
              />
            </div>
            <div>
              <label className="block font-mono text-[9px] text-[#8291A5] mb-1">RETRY DELAY (S)</label>
              <input
                type="number"
                step={0.5}
                value={cfg.retry_delay_sec ?? 1.0}
                onChange={(e) => updateNodeConfig(node.id, { retry_delay_sec: parseFloat(e.target.value || '1') })}
                className="w-full bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-2 py-1 font-mono text-[11px] text-[#E8F0F7]"
              />
            </div>
          </div>
        </div>

        {/* Raw JSON Config Editor for full flexibility */}
        <div className="space-y-1.5 pt-2 border-t border-[rgba(120,160,190,0.14)]">
          <label className="block font-mono text-[10px] text-[#8291A5] uppercase">Raw Config JSON</label>
          <div className="h-32 border border-[rgba(120,160,190,0.2)] rounded overflow-hidden">
            <Editor
              height="100%"
              defaultLanguage="json"
              theme="vs-dark"
              value={JSON.stringify(cfg, null, 2)}
              onChange={(val) => {
                try {
                  const parsed = JSON.parse(val || '{}')
                  updateNodeConfig(node.id, parsed)
                } catch {
                  // wait for valid JSON
                }
              }}
              options={{ minimap: { enabled: false }, fontSize: 10, lineNumbers: 'off', scrollBeyondLastLine: false }}
            />
          </div>
        </div>

        {/* Live Output Inspection */}
        {(d.lastOutput !== undefined || d.lastError) && (
          <div className="space-y-1.5 pt-2 border-t border-[rgba(120,160,190,0.14)]">
            <div className="font-mono text-[10px] text-[#00E5A8] uppercase">Last Execution Output</div>
            <pre className="bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded p-2 font-mono text-[10px] text-[#E8F0F7] max-h-48 overflow-auto whitespace-pre-wrap">
              {d.lastError ? d.lastError : typeof d.lastOutput === 'string' ? d.lastOutput : JSON.stringify(d.lastOutput, null, 2)}
            </pre>
          </div>
        )}
      </div>
    </aside>
  )
}
