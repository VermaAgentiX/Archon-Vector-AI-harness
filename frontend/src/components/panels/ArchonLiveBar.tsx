import { useState } from 'react'
import { Activity, Send, Sparkles } from 'lucide-react'
import { api } from '../../services/api'
import { useStudioStore } from '../../stores/studioStore'

export function ArchonLiveBar() {
  const [prompt, setPrompt] = useState('')
  const [sending, setSending] = useState(false)
  const archonActivity = useStudioStore((s) => s.archonActivity)
  const selectedProvider = useStudioStore((s) => s.selectedProvider)
  const selectedModel = useStudioStore((s) => s.selectedModel)
  const loadWorkflowGraph = useStudioStore((s) => s.loadWorkflowGraph)
  const setActiveExecution = useStudioStore((s) => s.setActiveExecution)
  const setActiveNav = useStudioStore((s) => s.setActiveNav)
  const setConsoleTab = useStudioStore((s) => s.setConsoleTab)

  const handleDispatch = async (e?: React.FormEvent) => {
    e?.preventDefault()
    const q = prompt.trim()
    if (!q || sending) return
    setSending(true)
    try {
      const res = await api.askArchon(q, selectedProvider, selectedModel)
      if (res.workflow) {
        loadWorkflowGraph(res.workflow)
      }
      setActiveExecution(res.execution_id, 'RUNNING')
      setActiveNav('workflow_canvas')
      setConsoleTab('logs')
      setPrompt('')
    } catch (err: any) {
      alert(`ARCHON dispatch error: ${err.message}`)
    } finally {
      setSending(false)
    }
  }

  const stageColor =
    archonActivity?.stage === 'started'
      ? 'text-[#00C8FF] border-[#00C8FF]/45 bg-[#00C8FF]/10'
      : archonActivity?.stage === 'failed'
      ? 'text-[#FF4D67] border-[#FF4D67]/45 bg-[#FF4D67]/10'
      : 'text-[#00E5A8] border-[#00E5A8]/40 bg-[#00E5A8]/10'

  return (
    <div className="h-9 shrink-0 bg-[#07090D] border-b border-[rgba(120,160,190,0.16)] px-3 flex items-center justify-between gap-3">
      <form onSubmit={handleDispatch} className="flex items-center gap-2 flex-1 max-w-2xl">
        <div className="flex items-center gap-1.5 text-[#00E5A8] font-mono text-[10px] tracking-wider shrink-0">
          <Sparkles className="w-3.5 h-3.5" />
          <span>ARCHON</span>
        </div>
        <input
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
          placeholder="Command ARCHON across NEXUS-OS & FastMCP (e.g. 'Check CPU usage and list open windows')..."
          className="flex-1 bg-[#0B0F15] border border-[rgba(120,160,190,0.2)] focus:border-[#00E5A8]/60 rounded px-2.5 py-1 text-[11px] text-[#E8F0F7] outline-none"
        />
        <button
          type="submit"
          disabled={sending || !prompt.trim()}
          className="px-2.5 py-1 rounded bg-[#00C8FF]/15 hover:bg-[#00C8FF]/25 border border-[#00C8FF]/40 text-[#00C8FF] font-mono text-[10px] font-semibold flex items-center gap-1 disabled:opacity-40 cursor-pointer shrink-0"
        >
          <Send className="w-3 h-3" />
          <span>{sending ? 'DISPATCHING...' : 'ASK ARCHON'}</span>
        </button>
      </form>

      {/* Live MCP Real-Time Interaction Stream Pill */}
      <div className="flex items-center gap-2 shrink-0 min-w-0">
        {archonActivity ? (
          <div className={`flex items-center gap-2 px-2.5 py-0.5 rounded border font-mono text-[10px] max-w-[420px] ${stageColor}`}>
            <Activity className={`w-3 h-3 shrink-0 ${archonActivity.stage === 'started' ? 'animate-pulse' : ''}`} />
            <span className="truncate">
              MCP [{archonActivity.stage.toUpperCase()}] {archonActivity.tool_name}
              {archonActivity.duration_ms ? ` (${archonActivity.duration_ms}ms)` : ''}
            </span>
          </div>
        ) : (
          <div className="font-mono text-[10px] text-[#8291A5] px-2">
            ARCHON MCP WATCH // STANDBY
          </div>
        )}
      </div>
    </div>
  )
}
