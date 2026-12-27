import { useState } from 'react'
import { ChevronDown, ChevronUp, Trash2, Terminal as TerminalIcon } from 'lucide-react'
import { useStudioStore } from '../../stores/studioStore'

const TABS = [
  { id: 'logs', label: 'Execution Logs' },
  { id: 'events', label: 'Agent Events' },
  { id: 'tools', label: 'Tool Calls' },
  { id: 'errors', label: 'Errors' },
  { id: 'performance', label: 'Performance' },
  { id: 'terminal', label: 'Terminal' },
] as const

export function BottomConsole() {
  const consoleOpen = useStudioStore((s) => s.consoleOpen)
  const consoleTab = useStudioStore((s) => s.consoleTab)
  const setConsoleOpen = useStudioStore((s) => s.setConsoleOpen)
  const setConsoleTab = useStudioStore((s) => s.setConsoleTab)
  const events = useStudioStore((s) => s.events)
  const clearEvents = useStudioStore((s) => s.clearEvents)
  const [filter, setFilter] = useState('')

  const filtered = events.filter((e) => {
    if (consoleTab === 'events' && !e.event_type.startsWith('agent_') && !e.event_type.startsWith('node_')) return false
    if (consoleTab === 'tools' && !e.event_type.startsWith('tool_call') && !e.event_type.startsWith('mcp_')) return false
    if (consoleTab === 'errors' && e.event_type !== 'node_failed' && e.event_type !== 'workflow_failed' && e.event_type !== 'execution_error') return false
    if (consoleTab === 'performance' && e.event_type !== 'node_completed' && e.event_type !== 'workflow_completed') return false
    if (filter.trim()) {
      const s = JSON.stringify(e).toLowerCase()
      return s.includes(filter.trim().toLowerCase())
    }
    return true
  })

  const badgeColor = (type: string) => {
    if (type.includes('failed') || type.includes('error')) return 'text-[#FF4D67]'
    if (type.includes('completed') || type.includes('connected')) return 'text-[#00E5A8]'
    if (type.includes('waiting') || type.includes('paused') || type.includes('retrying') || type.includes('approval')) return 'text-[#FFB547]'
    return 'text-[#00C8FF]'
  }

  return (
    <section
      className={`shrink-0 bg-[#0B0F15] border-t border-[rgba(120,160,190,0.18)] flex flex-col transition-all duration-200 ${
        consoleOpen ? 'h-[195px]' : 'h-[34px]'
      }`}
    >
      {/* Header bar */}
      <div className="h-[34px] px-3 flex items-center justify-between border-b border-[rgba(120,160,190,0.12)] shrink-0">
        <div className="flex items-center gap-1 overflow-x-auto">
          <TerminalIcon className="w-3.5 h-3.5 text-[#00E5A8] mr-1.5 shrink-0" />
          {TABS.map((t) => (
            <button
              key={t.id}
              onClick={() => setConsoleTab(t.id)}
              className={`px-2.5 py-1 rounded font-mono text-[10px] tracking-wide transition-colors cursor-pointer whitespace-nowrap ${
                consoleTab === t.id && consoleOpen
                  ? 'bg-[#151C26] text-[#00E5A8] border border-[rgba(120,160,190,0.22)]'
                  : 'text-[#8291A5] hover:text-[#E8F0F7]'
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>

        <div className="flex items-center gap-2 shrink-0">
          {consoleOpen && (
            <>
              <input
                value={filter}
                onChange={(e) => setFilter(e.target.value)}
                placeholder="Filter telemetry..."
                className="bg-[#07090D] border border-[rgba(120,160,190,0.18)] rounded px-2 py-0.5 font-mono text-[10px] text-[#E8F0F7] outline-none w-36"
              />
              <button
                onClick={clearEvents}
                title="Clear console"
                className="p-1 rounded hover:bg-[#151C26] text-[#8291A5] hover:text-[#FF4D67] cursor-pointer"
              >
                <Trash2 className="w-3 h-3" />
              </button>
            </>
          )}
          <button
            onClick={() => setConsoleOpen(!consoleOpen)}
            className="p-1 rounded hover:bg-[#151C26] text-[#8291A5] hover:text-[#E8F0F7] cursor-pointer"
          >
            {consoleOpen ? <ChevronDown className="w-3.5 h-3.5" /> : <ChevronUp className="w-3.5 h-3.5" />}
          </button>
        </div>
      </div>

      {/* Console Body */}
      {consoleOpen && (
        <div className="flex-1 overflow-y-auto px-3 py-1.5 font-mono text-[11px] bg-[#07090D]/90 space-y-1">
          {filtered.length === 0 ? (
            <div className="text-[#8291A5]/70 py-4 text-center">
              Awaiting runtime execution events... Click RUN to execute the active workflow.
            </div>
          ) : (
            filtered
              .slice(-100)
              .reverse()
              .map((evt, idx) => (
                <div
                  key={`${evt.timestamp}-${idx}`}
                  className="flex items-start gap-2.5 py-0.5 border-b border-[rgba(120,160,190,0.06)] hover:bg-[#10151D]/60 px-1 rounded"
                >
                  <span className="text-[#8291A5] shrink-0 text-[10px]">
                    {evt.timestamp.slice(11, 19)}
                  </span>
                  <span className={`shrink-0 font-semibold text-[10px] w-36 truncate ${badgeColor(evt.event_type)}`}>
                    [{evt.event_type}]
                  </span>
                  {evt.execution_id && (
                    <span className="text-[#8291A5] shrink-0 text-[10px]">{evt.execution_id.slice(0, 14)}</span>
                  )}
                  {evt.node_id && (
                    <span className="text-[#A78BFA] shrink-0 text-[10px]">@{evt.node_id}</span>
                  )}
                  <span className="text-[#E8F0F7]/90 truncate flex-1">
                    {JSON.stringify(evt.payload)}
                  </span>
                </div>
              ))
          )}
        </div>
      )}
    </section>
  )
}
