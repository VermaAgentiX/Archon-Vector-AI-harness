import { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { Bot, Copy, Play, Plus, Trash2 } from 'lucide-react'
import { api } from '../services/api'
import { useStudioStore } from '../stores/studioStore'
import type { AgentInfo } from '../types/studio'

export function AgentRegistryPage() {
  const qc = useQueryClient()
  const nodes = useStudioStore((s) => s.nodes)
  const setNodes = useStudioStore((s) => s.setNodes)
  const setActiveNav = useStudioStore((s) => s.setActiveNav)

  const { data } = useQuery({ queryKey: ['agents'], queryFn: api.getAgents })
  const agents: AgentInfo[] = data?.agents || []

  const [selected, setSelected] = useState<AgentInfo | null>(null)
  const [testPrompt, setTestPrompt] = useState('List workspace files and summarize project structure.')
  const [testOutput, setTestOutput] = useState<any>(null)
  const [testing, setTesting] = useState(false)

  const active = selected || agents[0] || null

  const [draft, setDraft] = useState<Partial<AgentInfo> | null>(null)
  const current = draft || active

  const handleSave = async () => {
    if (!current?.name) return
    await api.saveAgent(current)
    setDraft(null)
    await qc.invalidateQueries({ queryKey: ['agents'] })
  }

  const handleNew = () => {
    setDraft({
      name: 'NEW-AGENT // Specialist',
      role: 'Autonomous Worker',
      description: 'Reusable workflow agent',
      provider: 'gemini',
      model: 'gemini-2.5-flash',
      system_prompt: 'You are a helpful autonomous agent.',
      mcp_servers: ['workspace-tools'],
      max_iterations: 5,
    })
  }

  const handleTest = async () => {
    if (!active) return
    setTesting(true)
    setTestOutput(null)
    try {
      const res = await api.testAgent(active.agent_id, testPrompt)
      setTestOutput(res)
      await qc.invalidateQueries({ queryKey: ['agents'] })
    } finally {
      setTesting(false)
    }
  }

  const addAgentToCanvas = (ag: AgentInfo) => {
    const id = `agent_${Date.now().toString(36).slice(-4)}`
    setNodes([
      ...nodes,
      {
        id,
        type: 'agentflowNode',
        position: { x: 260, y: 180 },
        data: {
          label: ag.name,
          nodeType: 'ai_agent',
          category: 'agent',
          description: ag.description,
          config: {
            provider: ag.provider,
            model: ag.model,
            system_prompt: ag.system_prompt,
            mcp_servers: ag.mcp_servers || ['workspace-tools'],
            max_iterations: ag.max_iterations || 5,
          },
          inputs: ['input'],
          outputs: ['output'],
          status: 'IDLE',
        },
      },
    ])
    setActiveNav('workflow_canvas')
  }

  return (
    <div className="flex-1 h-full overflow-y-auto bg-[#07090D] avalon-grid-bg p-5 space-y-5">
      <div className="flex items-center justify-between border-b border-[rgba(120,160,190,0.18)] pb-3.5">
        <div>
          <div className="font-mono text-[10px] tracking-[0.2em] text-[#00E5A8] uppercase">AGENT REGISTRY // FLEET</div>
          <h1 className="font-['Space_Grotesk'] text-xl font-bold text-[#E8F0F7]">Reusable Autonomous Agents</h1>
        </div>
        <button
          onClick={handleNew}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded bg-[#00E5A8] text-[#07090D] font-mono text-[11px] font-semibold cursor-pointer"
        >
          <Plus className="w-3.5 h-3.5" /> NEW AGENT
        </button>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-4">
        {/* Agent Cards */}
        <div className="xl:col-span-5 space-y-2.5">
          {agents.map((ag) => (
            <div
              key={ag.agent_id}
              onClick={() => {
                setSelected(ag)
                setDraft(null)
              }}
              className={`tech-panel rounded-md p-3.5 cursor-pointer transition-all space-y-2 ${
                active?.agent_id === ag.agent_id ? 'border-[#00E5A8]/60 bg-[#151C26]' : ''
              }`}
            >
              <div className="flex items-start justify-between gap-2">
                <div className="flex items-center gap-2 min-w-0">
                  <Bot className="w-4 h-4 text-[#00E5A8] shrink-0" />
                  <div className="min-w-0">
                    <div className="text-[13px] font-semibold text-[#E8F0F7] truncate">{ag.name}</div>
                    <div className="font-mono text-[10px] text-[#00C8FF]">{ag.role}</div>
                  </div>
                </div>
                <div className="flex items-center gap-1">
                  <button
                    onClick={(e) => {
                      e.stopPropagation()
                      addAgentToCanvas(ag)
                    }}
                    className="px-2 py-0.5 rounded bg-[#00E5A8]/15 border border-[#00E5A8]/35 font-mono text-[9px] text-[#00E5A8] cursor-pointer"
                  >
                    + CANVAS
                  </button>
                  <button
                    onClick={async (e) => {
                      e.stopPropagation()
                      await api.saveAgent({ ...ag, agent_id: undefined, name: `${ag.name} (Copy)` })
                      await qc.invalidateQueries({ queryKey: ['agents'] })
                    }}
                    className="p-1 text-[#8291A5] hover:text-[#00C8FF] cursor-pointer"
                  >
                    <Copy className="w-3.5 h-3.5" />
                  </button>
                  <button
                    onClick={async (e) => {
                      e.stopPropagation()
                      await api.deleteAgent(ag.agent_id)
                      await qc.invalidateQueries({ queryKey: ['agents'] })
                    }}
                    className="p-1 text-[#8291A5] hover:text-[#FF4D67] cursor-pointer"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>
              <div className="text-[11px] text-[#8291A5]">{ag.description}</div>
              <div className="flex items-center justify-between font-mono text-[10px] text-[#8291A5] pt-1 border-t border-[rgba(120,160,190,0.12)]">
                <span>{ag.provider}/{ag.model}</span>
                <span>{ag.total_runs} runs · {ag.avg_duration_ms}ms avg</span>
              </div>
            </div>
          ))}
        </div>

        {/* Agent Editor + Live Test Harness */}
        {current && (
          <div className="xl:col-span-7 tech-panel rounded-md p-4 space-y-4">
            <div className="flex items-center justify-between border-b border-[rgba(120,160,190,0.14)] pb-2.5">
              <div className="font-mono text-[11px] text-[#00C8FF] uppercase">Agent Configuration</div>
              <button
                onClick={handleSave}
                className="px-3 py-1 rounded bg-[#00E5A8] text-[#07090D] font-mono text-[11px] font-semibold cursor-pointer"
              >
                SAVE AGENT
              </button>
            </div>

            <div className="grid grid-cols-2 gap-3 text-[12px]">
              <div>
                <label className="block font-mono text-[9px] text-[#8291A5] mb-1">NAME</label>
                <input
                  value={current.name || ''}
                  onChange={(e) => setDraft({ ...current, name: e.target.value })}
                  className="w-full bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-2.5 py-1.5"
                />
              </div>
              <div>
                <label className="block font-mono text-[9px] text-[#8291A5] mb-1">ROLE</label>
                <input
                  value={current.role || ''}
                  onChange={(e) => setDraft({ ...current, role: e.target.value })}
                  className="w-full bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-2.5 py-1.5"
                />
              </div>
              <div>
                <label className="block font-mono text-[9px] text-[#8291A5] mb-1">PROVIDER</label>
                <select
                  value={current.provider || 'gemini'}
                  onChange={(e) => setDraft({ ...current, provider: e.target.value })}
                  className="w-full bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-2.5 py-1.5 font-mono"
                >
                  <option value="gemini">gemini</option>
                  <option value="openai">openai</option>
                  <option value="anthropic">anthropic</option>
                  <option value="ollama">ollama</option>
                </select>
              </div>
              <div>
                <label className="block font-mono text-[9px] text-[#8291A5] mb-1">MODEL</label>
                <input
                  value={current.model || ''}
                  onChange={(e) => setDraft({ ...current, model: e.target.value })}
                  className="w-full bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-2.5 py-1.5 font-mono"
                />
              </div>
            </div>

            <div>
              <label className="block font-mono text-[9px] text-[#8291A5] mb-1">SYSTEM PROMPT</label>
              <textarea
                rows={3}
                value={current.system_prompt || ''}
                onChange={(e) => setDraft({ ...current, system_prompt: e.target.value })}
                className="w-full bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded p-2 text-[12px]"
              />
            </div>

            {/* Live Test Runner */}
            {active && !draft && (
              <div className="pt-3 border-t border-[rgba(120,160,190,0.14)] space-y-2.5">
                <div className="font-mono text-[10px] text-[#00E5A8] uppercase">Direct Agent Test Harness</div>
                <div className="flex gap-2">
                  <input
                    value={testPrompt}
                    onChange={(e) => setTestPrompt(e.target.value)}
                    className="flex-1 bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-2.5 py-1.5 text-[12px]"
                  />
                  <button
                    onClick={handleTest}
                    disabled={testing}
                    className="px-3.5 py-1.5 rounded bg-[#00C8FF] text-[#07090D] font-mono text-[11px] font-semibold flex items-center gap-1.5 cursor-pointer"
                  >
                    <Play className="w-3.5 h-3.5 fill-current" /> {testing ? 'RUNNING...' : 'TEST AGENT'}
                  </button>
                </div>
                {testOutput && (
                  <pre className="bg-[#07090D] border border-[rgba(120,160,190,0.18)] rounded p-3 font-mono text-[11px] text-[#E8F0F7] max-h-56 overflow-auto whitespace-pre-wrap">
                    {JSON.stringify(testOutput, null, 2)}
                  </pre>
                )}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
