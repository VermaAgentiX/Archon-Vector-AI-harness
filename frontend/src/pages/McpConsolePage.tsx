import { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { Play, Plug, Plus, RefreshCw, Trash2, Unplug, Upload, Wrench } from 'lucide-react'
import { api } from '../services/api'
import { useStudioStore } from '../stores/studioStore'
import type { McpServerInfo, McpToolDef } from '../types/studio'

export function McpConsolePage({ mode = 'servers' }: { mode?: 'servers' | 'tools' }) {
  const qc = useQueryClient()
  const nodes = useStudioStore((s) => s.nodes)
  const setNodes = useStudioStore((s) => s.setNodes)
  const setActiveNav = useStudioStore((s) => s.setActiveNav)

  const { data } = useQuery({ queryKey: ['mcp-servers'], queryFn: api.getMcpServers, refetchInterval: 5000 })
  const servers: McpServerInfo[] = data?.servers || []

  const [selectedServerId, setSelectedServerId] = useState<string>('workspace-tools')
  const [selectedTool, setSelectedTool] = useState<McpToolDef | null>(null)
  const [toolArgsText, setToolArgsText] = useState('{}')
  const [toolOutput, setToolOutput] = useState<any>(null)
  const [busyId, setBusyId] = useState<string | null>(null)

  // Add Server form
  const [showAdd, setShowAdd] = useState(false)
  const [newName, setNewName] = useState('')
  const [newTransport, setNewTransport] = useState<'stdio' | 'streamable_http'>('stdio')
  const [newCommand, setNewCommand] = useState('python')
  const [newArgs, setNewArgs] = useState('')
  const [newUrl, setNewUrl] = useState('http://127.0.0.1:8765/mcp')
  const [jsonImport, setJsonImport] = useState('')
  const [showJsonImport, setShowJsonImport] = useState(false)

  const activeServer = servers.find((s) => s.server_id === selectedServerId) || servers[0]
  const allTools: McpToolDef[] = servers.flatMap((s) => (s.connected ? s.tools : []))

  const handleConnectToggle = async (srv: McpServerInfo) => {
    setBusyId(srv.server_id)
    try {
      if (srv.connected) await api.disconnectMcpServer(srv.server_id)
      else await api.connectMcpServer(srv.server_id)
      await qc.invalidateQueries({ queryKey: ['mcp-servers'] })
    } finally {
      setBusyId(null)
    }
  }

  const handleCreateServer = async () => {
    if (!newName.trim()) return
    await api.saveMcpServer({
      name: newName.trim(),
      transport: newTransport,
      command: newTransport === 'stdio' ? newCommand : '',
      args: newTransport === 'stdio' ? newArgs.split(' ').filter(Boolean) : [],
      url: newTransport === 'streamable_http' ? newUrl : '',
      auto_connect: true,
    })
    setNewName('')
    setShowAdd(false)
    await qc.invalidateQueries({ queryKey: ['mcp-servers'] })
  }

  const handleImportJson = async () => {
    try {
      const parsed = JSON.parse(jsonImport)
      await api.importMcpJson(parsed.mcpServers || parsed)
      setShowJsonImport(false)
      setJsonImport('')
      await qc.invalidateQueries({ queryKey: ['mcp-servers'] })
    } catch (e: any) {
      alert(`Invalid JSON: ${e.message}`)
    }
  }

  const handleInvokeTool = async () => {
    if (!selectedTool) return
    let args = {}
    try {
      args = JSON.parse(toolArgsText || '{}')
    } catch (e: any) {
      setToolOutput({ ok: false, error: `Invalid JSON arguments: ${e.message}` })
      return
    }
    const res = await api.callMcpTool(selectedTool.server_id, selectedTool.name, args)
    setToolOutput(res)
  }

  const handleAddToolToCanvas = (tool: McpToolDef) => {
    const id = `mcp_tool_${Date.now().toString(36).slice(-4)}`
    setNodes([
      ...nodes,
      {
        id,
        type: 'agentflowNode',
        position: { x: 260 + (nodes.length % 4) * 60, y: 140 + (nodes.length % 4) * 60 },
        data: {
          label: tool.name,
          nodeType: 'mcp_tool',
          category: 'mcp',
          description: tool.description,
          config: { server_id: tool.server_id, tool_name: tool.name, arguments: {} },
          inputs: ['arguments'],
          outputs: ['result'],
          status: 'IDLE',
        },
      },
    ])
    setActiveNav('workflow_canvas')
  }

  return (
    <div className="flex-1 h-full overflow-y-auto bg-[#07090D] avalon-grid-bg p-5 space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[rgba(120,160,190,0.18)] pb-3.5">
        <div>
          <div className="font-mono text-[10px] tracking-[0.2em] text-[#A78BFA] uppercase">
            FASTMCP // PROTOCOL CONSOLE
          </div>
          <h1 className="font-['Space_Grotesk'] text-xl font-bold text-[#E8F0F7]">
            {mode === 'tools' ? 'MCP Tool Registry & Tester' : 'MCP Servers & Live Topology'}
          </h1>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={() => setShowJsonImport((v) => !v)}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded tech-panel font-mono text-[11px] text-[#00C8FF] cursor-pointer"
          >
            <Upload className="w-3.5 h-3.5" /> IMPORT JSON
          </button>
          <button
            onClick={() => setShowAdd((v) => !v)}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded bg-[#00E5A8] text-[#07090D] font-mono text-[11px] font-semibold cursor-pointer"
          >
            <Plus className="w-3.5 h-3.5" /> ADD MCP SERVER
          </button>
        </div>
      </div>

      {/* Add Server Modal / Inline Form */}
      {showAdd && (
        <div className="tech-panel rounded-md p-4 space-y-3 border-[#00E5A8]/40">
          <div className="font-mono text-[11px] text-[#00E5A8] uppercase">Register FastMCP Server</div>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
            <input
              value={newName}
              onChange={(e) => setNewName(e.target.value)}
              placeholder="Server name (e.g. desktop-automation)"
              className="bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-2.5 py-1.5 text-[12px]"
            />
            <select
              value={newTransport}
              onChange={(e) => setNewTransport(e.target.value as any)}
              className="bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-2.5 py-1.5 font-mono text-[12px]"
            >
              <option value="stdio">STDIO Transport</option>
              <option value="streamable_http">Streamable HTTP</option>
            </select>
            {newTransport === 'stdio' ? (
              <>
                <input
                  value={newCommand}
                  onChange={(e) => setNewCommand(e.target.value)}
                  placeholder="Command (e.g. python)"
                  className="bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-2.5 py-1.5 font-mono text-[12px]"
                />
                <input
                  value={newArgs}
                  onChange={(e) => setNewArgs(e.target.value)}
                  placeholder="Args (e.g. server.py --stdio)"
                  className="bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-2.5 py-1.5 font-mono text-[12px]"
                />
              </>
            ) : (
              <input
                value={newUrl}
                onChange={(e) => setNewUrl(e.target.value)}
                placeholder="http://127.0.0.1:8765/mcp"
                className="md:col-span-2 bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-2.5 py-1.5 font-mono text-[12px]"
              />
            )}
          </div>
          <div className="flex justify-end gap-2">
            <button onClick={() => setShowAdd(false)} className="px-3 py-1 rounded text-[11px] text-[#8291A5] cursor-pointer">Cancel</button>
            <button onClick={handleCreateServer} className="px-3 py-1 rounded bg-[#00E5A8] text-[#07090D] font-mono text-[11px] font-semibold cursor-pointer">
              Save & Connect
            </button>
          </div>
        </div>
      )}

      {showJsonImport && (
        <div className="tech-panel rounded-md p-4 space-y-2 border-[#00C8FF]/40">
          <div className="font-mono text-[11px] text-[#00C8FF]">Paste mcpServers JSON Config</div>
          <textarea
            rows={5}
            value={jsonImport}
            onChange={(e) => setJsonImport(e.target.value)}
            placeholder={'{\n  "mcpServers": {\n    "my-server": { "command": "python", "args": ["server.py"] }\n  }\n}'}
            className="w-full bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded p-2 font-mono text-[11px]"
          />
          <div className="flex justify-end gap-2">
            <button onClick={() => setShowJsonImport(false)} className="px-3 py-1 text-[11px] text-[#8291A5] cursor-pointer">Cancel</button>
            <button onClick={handleImportJson} className="px-3 py-1 rounded bg-[#00C8FF] text-[#07090D] font-mono text-[11px] font-semibold cursor-pointer">Import</button>
          </div>
        </div>
      )}

      {/* Visual MCP Topology Bus (Inspired by Image #7) */}
      {mode === 'servers' && (
        <div className="tech-panel rounded-md p-4">
          <div className="flex items-center justify-between mb-3">
            <span className="font-mono text-[10px] tracking-[0.16em] text-[#00C8FF] uppercase">
              MCP Topology // AI Agents → MCP Client Bus → Live FastMCP Servers → Tools
            </span>
            <span className="font-mono text-[10px] text-[#00E5A8]">
              {servers.filter((s) => s.connected).length} CONNECTED · {allTools.length} DISCOVERED TOOLS
            </span>
          </div>
          <div className="bg-[#07090D]/80 border border-[rgba(120,160,190,0.14)] rounded p-4 flex flex-col items-center gap-4">
            <div className="flex items-center gap-4 flex-wrap justify-center">
              {['AGENTFLOW RUNTIME', 'PLANNER / CODING AGENTS', 'WORKSTATION PILOT'].map((ag) => (
                <div key={ag} className="px-3 py-1.5 rounded border border-[#00C8FF]/40 bg-[#10151D] font-mono text-[10px] text-[#00C8FF]">
                  {ag}
                </div>
              ))}
            </div>
            <div className="w-full max-w-2xl border-t border-dashed border-[#A78BFA]/60 relative flex justify-center">
              <span className="-mt-2.5 px-3 py-0.5 rounded-full bg-[#10151D] border border-[#A78BFA]/45 font-mono text-[10px] text-[#A78BFA]">
                tools/list · tools/call · FastMCP Standard Bus
              </span>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-3 w-full max-w-4xl">
              {servers.map((s) => (
                <div
                  key={s.server_id}
                  onClick={() => setSelectedServerId(s.server_id)}
                  className={`p-3 rounded border cursor-pointer transition-all ${
                    s.connected
                      ? 'bg-[#10151D] border-[#00E5A8]/45 shadow-[0_0_16px_rgba(0,229,168,0.10)]'
                      : 'bg-[#0B0F15] border-[rgba(120,160,190,0.18)]'
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <span className="font-mono text-[11px] font-semibold text-[#E8F0F7]">{s.name}</span>
                    <span
                      className={`font-mono text-[9px] px-1.5 py-0.5 rounded ${
                        s.connected ? 'bg-[#00E5A8]/15 text-[#00E5A8]' : 'bg-[#FF4D67]/15 text-[#FF4D67]'
                      }`}
                    >
                      {s.status}
                    </span>
                  </div>
                  <div className="font-mono text-[10px] text-[#8291A5] mt-1">
                    {s.transport} · {s.tool_count} tools · {s.call_count} calls
                  </div>
                  {s.last_error && <div className="font-mono text-[9px] text-[#FF4D67] mt-1 truncate">{s.last_error}</div>}
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Server List + Discovered Tools + Interactive Tool Tester */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-4">
        {/* Left: Registered Servers */}
        <div className="xl:col-span-4 tech-panel rounded-md p-3.5 space-y-2.5">
          <div className="font-mono text-[10px] text-[#8291A5] uppercase tracking-wider">Registered MCP Servers</div>
          {servers.map((srv) => (
            <div
              key={srv.server_id}
              onClick={() => setSelectedServerId(srv.server_id)}
              className={`p-3 rounded border transition-all cursor-pointer space-y-2 ${
                activeServer?.server_id === srv.server_id
                  ? 'bg-[#151C26] border-[#00C8FF]/55'
                  : 'bg-[#0B0F15] border-[rgba(120,160,190,0.16)]'
              }`}
            >
              <div className="flex items-center justify-between gap-2">
                <div className="min-w-0">
                  <div className="text-[13px] font-semibold text-[#E8F0F7] truncate">{srv.name}</div>
                  <div className="font-mono text-[10px] text-[#8291A5] truncate">
                    {srv.transport === 'stdio' ? `${srv.command} ${srv.args.join(' ')}` : srv.url}
                  </div>
                </div>
                <div className="flex items-center gap-1 shrink-0">
                  <button
                    onClick={(e) => {
                      e.stopPropagation()
                      handleConnectToggle(srv)
                    }}
                    disabled={busyId === srv.server_id}
                    className={`px-2 py-1 rounded font-mono text-[10px] flex items-center gap-1 cursor-pointer ${
                      srv.connected
                        ? 'bg-[#00E5A8]/15 text-[#00E5A8] border border-[#00E5A8]/35'
                        : 'bg-[#00C8FF]/15 text-[#00C8FF] border border-[#00C8FF]/35'
                    }`}
                  >
                    {busyId === srv.server_id ? (
                      <RefreshCw className="w-3 h-3 animate-spin" />
                    ) : srv.connected ? (
                      <Unplug className="w-3 h-3" />
                    ) : (
                      <Plug className="w-3 h-3" />
                    )}
                    <span>{srv.connected ? 'DISCONNECT' : 'CONNECT'}</span>
                  </button>
                  <button
                    onClick={async (e) => {
                      e.stopPropagation()
                      await api.deleteMcpServer(srv.server_id)
                      await qc.invalidateQueries({ queryKey: ['mcp-servers'] })
                    }}
                    className="p-1 rounded text-[#8291A5] hover:text-[#FF4D67] cursor-pointer"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>
              <div className="flex items-center justify-between font-mono text-[10px] text-[#8291A5]">
                <span>LATENCY: {srv.latency_ms} ms</span>
                <span>TOOLS: {srv.tool_count}</span>
              </div>
            </div>
          ))}
        </div>

        {/* Center: Discovered Tools */}
        <div className="xl:col-span-4 tech-panel rounded-md p-3.5 space-y-2.5 max-h-[480px] overflow-y-auto">
          <div className="font-mono text-[10px] text-[#8291A5] uppercase tracking-wider">
            {mode === 'tools' ? `All Live Tools (${allTools.length})` : `Tools on ${activeServer?.name || 'Server'}`}
          </div>
          {(mode === 'tools' ? allTools : activeServer?.tools || []).length === 0 ? (
            <div className="text-[12px] text-[#8291A5] py-8 text-center">
              Connect the MCP server to discover live tools and JSON input schemas.
            </div>
          ) : (
            (mode === 'tools' ? allTools : activeServer?.tools || []).map((t) => (
              <div
                key={`${t.server_id}-${t.name}`}
                onClick={() => {
                  setSelectedTool(t)
                  setToolArgsText('{}')
                  setToolOutput(null)
                }}
                className={`p-2.5 rounded border cursor-pointer transition-all space-y-1.5 ${
                  selectedTool?.name === t.name && selectedTool?.server_id === t.server_id
                    ? 'bg-[#151C26] border-[#A78BFA]'
                    : 'bg-[#0B0F15] border-[rgba(120,160,190,0.16)]'
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="font-mono text-[11px] font-semibold text-[#A78BFA] flex items-center gap-1.5">
                    <Wrench className="w-3 h-3" /> {t.name}
                  </span>
                  <button
                    onClick={(e) => {
                      e.stopPropagation()
                      handleAddToolToCanvas(t)
                    }}
                    className="px-2 py-0.5 rounded bg-[#00E5A8]/15 border border-[#00E5A8]/35 font-mono text-[9px] text-[#00E5A8] cursor-pointer"
                  >
                    + CANVAS
                  </button>
                </div>
                <div className="text-[11px] text-[#8291A5]">{t.description || 'No description'}</div>
              </div>
            ))
          )}
        </div>

        {/* Right: Schema Inspector & Live Tool Tester */}
        <div className="xl:col-span-4 tech-panel rounded-md p-3.5 space-y-3">
          <div className="font-mono text-[10px] text-[#00E5A8] uppercase tracking-wider">Tool Schema & Live Tester</div>
          {!selectedTool ? (
            <div className="text-[12px] text-[#8291A5] py-8 text-center">Select a discovered tool to inspect its JSON schema and invoke it live.</div>
          ) : (
            <>
              <div>
                <div className="font-mono text-[12px] font-semibold text-[#E8F0F7]">{selectedTool.name}</div>
                <div className="font-mono text-[10px] text-[#8291A5]">Server: {selectedTool.server_id}</div>
              </div>
              <div>
                <div className="font-mono text-[9px] text-[#8291A5] mb-1">INPUT JSON SCHEMA</div>
                <pre className="bg-[#07090D] border border-[rgba(120,160,190,0.16)] rounded p-2 font-mono text-[10px] text-[#00C8FF] max-h-32 overflow-auto">
                  {JSON.stringify(selectedTool.inputSchema, null, 2)}
                </pre>
              </div>
              <div>
                <div className="font-mono text-[9px] text-[#8291A5] mb-1">ARGUMENTS JSON</div>
                <textarea
                  rows={3}
                  value={toolArgsText}
                  onChange={(e) => setToolArgsText(e.target.value)}
                  className="w-full bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded p-2 font-mono text-[11px] text-[#E8F0F7]"
                />
              </div>
              <button
                onClick={handleInvokeTool}
                className="w-full py-2 rounded bg-[#00E5A8] text-[#07090D] font-mono text-[11px] font-semibold flex items-center justify-center gap-1.5 cursor-pointer"
              >
                <Play className="w-3.5 h-3.5 fill-current" /> EXECUTE MCP TOOL
              </button>
              {toolOutput && (
                <div>
                  <div className="font-mono text-[9px] text-[#00E5A8] mb-1">EXECUTION RESULT</div>
                  <pre className="bg-[#07090D] border border-[rgba(120,160,190,0.16)] rounded p-2 font-mono text-[10px] text-[#E8F0F7] max-h-44 overflow-auto">
                    {JSON.stringify(toolOutput, null, 2)}
                  </pre>
                </div>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  )
}
