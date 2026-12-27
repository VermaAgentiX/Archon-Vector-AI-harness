import { memo } from 'react'
import { Handle, Position, type NodeProps } from '@xyflow/react'
import {
  Bot,
  Brain,
  Code2,
  Cpu,
  Database,
  GitBranch,
  Plug,
  Terminal,
  Zap,
  CheckCircle2,
  AlertTriangle,
  Clock,
  Loader2,
  PauseCircle,
  Ban,
  RefreshCw,
} from 'lucide-react'
import type { StudioNodeData } from '../../types/studio'

const CATEGORY_META: Record<string, { color: string; bg: string; label: string; Icon: any }> = {
  ai_llm: { color: '#00C8FF', bg: 'rgba(0, 200, 255, 0.10)', label: 'AI / LLM', Icon: Brain },
  agent: { color: '#00E5A8', bg: 'rgba(0, 229, 168, 0.10)', label: 'AGENT', Icon: Bot },
  mcp: { color: '#A78BFA', bg: 'rgba(167, 139, 250, 0.10)', label: 'FASTMCP', Icon: Plug },
  memory: { color: '#38BDF8', bg: 'rgba(56, 189, 248, 0.10)', label: 'MEMORY', Icon: Database },
  logic: { color: '#FFB547', bg: 'rgba(255, 181, 71, 0.10)', label: 'LOGIC', Icon: GitBranch },
  python: { color: '#34D399', bg: 'rgba(52, 211, 153, 0.10)', label: 'PYTHON', Icon: Code2 },
  io: { color: '#94A3B8', bg: 'rgba(148, 163, 184, 0.10)', label: 'I/O PORT', Icon: Terminal },
  general: { color: '#8291A5', bg: 'rgba(130, 145, 165, 0.10)', label: 'NODE', Icon: Cpu },
}

const STATUS_BADGE: Record<string, { color: string; text: string; Icon: any }> = {
  IDLE: { color: '#8291A5', text: 'IDLE', Icon: Zap },
  QUEUED: { color: '#00C8FF', text: 'QUEUED', Icon: Clock },
  RUNNING: { color: '#00C8FF', text: 'RUNNING', Icon: Loader2 },
  WAITING: { color: '#FFB547', text: 'WAITING', Icon: Clock },
  RETRYING: { color: '#FFB547', text: 'RETRYING', Icon: RefreshCw },
  COMPLETED: { color: '#00E5A8', text: 'COMPLETED', Icon: CheckCircle2 },
  FAILED: { color: '#FF4D67', text: 'FAILED', Icon: AlertTriangle },
  PAUSED: { color: '#FFB547', text: 'PAUSED', Icon: PauseCircle },
  CANCELLED: { color: '#FF4D67', text: 'CANCELLED', Icon: Ban },
  SKIPPED: { color: '#64748B', text: 'SKIPPED', Icon: Ban },
}

export const AgentFlowNode = memo(({ data, selected }: NodeProps) => {
  const d = data as unknown as StudioNodeData
  const meta = CATEGORY_META[d.category] || CATEGORY_META.general
  const statusInfo = STATUS_BADGE[d.status || 'IDLE'] || STATUS_BADGE.IDLE
  const CatIcon = meta.Icon
  const StatIcon = statusInfo.Icon

  const isRunning = d.status === 'RUNNING'
  const isCompleted = d.status === 'COMPLETED'
  const isFailed = d.status === 'FAILED'
  const isAgent = d.category === 'agent'

  let borderColor = selected ? meta.color : 'rgba(120, 160, 190, 0.22)'
  if (isCompleted) borderColor = '#00E5A8'
  if (isFailed) borderColor = '#FF4D67'
  if (isRunning) borderColor = '#00C8FF'

  const inputs = d.inputs?.length ? d.inputs : d.nodeType.endsWith('_input') ? [] : ['input']
  const outputs = d.outputs?.length ? d.outputs : d.nodeType.endsWith('_output') || d.nodeType === 'notification' ? [] : ['output']

  return (
    <div
      style={{ borderColor }}
      className={`min-w-[238px] max-w-[285px] rounded-md bg-[#10151D]/95 backdrop-blur-md border transition-all duration-200 shadow-[0_12px_30px_rgba(0,0,0,0.55)] ${
        isRunning ? 'node-state-running' : ''
      } ${selected ? 'ring-1 ring-[#00E5A8]/40' : ''}`}
    >
      {/* Top technical status header bar */}
      <div
        className="flex items-center justify-between px-2.5 py-1.5 border-b border-[rgba(120,160,190,0.14)] rounded-t-md"
        style={{ background: meta.bg }}
      >
        <div className="flex items-center gap-1.5 min-w-0">
          <span
            className="w-5 h-5 rounded flex items-center justify-center shrink-0 border border-white/10"
            style={{ color: meta.color, background: '#0B0F15' }}
          >
            <CatIcon className="w-3.5 h-3.5" />
          </span>
          <span className="font-mono text-[10px] tracking-wider uppercase truncate" style={{ color: meta.color }}>
            {meta.label}
          </span>
        </div>

        <div
          className="flex items-center gap-1 px-1.5 py-0.5 rounded bg-[#07090D]/80 border border-white/5 font-mono text-[9px] tracking-wider"
          style={{ color: statusInfo.color }}
        >
          <StatIcon className={`w-2.5 h-2.5 ${isRunning ? 'animate-spin' : ''}`} />
          <span>{statusInfo.text}</span>
        </div>
      </div>

      {/* Body */}
      <div className="px-3 py-2.5 space-y-2">
        <div>
          <div className="text-[13px] font-semibold text-[#E8F0F7] leading-tight truncate">{d.label}</div>
          <div className="font-mono text-[10px] text-[#8291A5] mt-0.5 truncate">{d.nodeType}</div>
        </div>

        {/* Rich inline Agent sub-slots inspired by reference image #1 */}
        {isAgent && (
          <div className="space-y-1.5 pt-1 border-t border-[rgba(120,160,190,0.12)]">
            <div className="flex items-center justify-between bg-[#0B0F15] border border-[rgba(120,160,190,0.14)] rounded px-2 py-1 text-[10px] font-mono">
              <span className="text-[#8291A5]">MODEL</span>
              <span className="text-[#00C8FF] truncate max-w-[140px]">
                {d.config?.provider || 'gemini'}/{d.config?.model || 'gemini-2.5-flash'}
              </span>
            </div>
            {Array.isArray(d.config?.mcp_servers) && d.config.mcp_servers.length > 0 && (
              <div className="flex items-center justify-between bg-[#0B0F15] border border-[rgba(120,160,190,0.14)] rounded px-2 py-1 text-[10px] font-mono">
                <span className="text-[#8291A5]">MCP BUS</span>
                <span className="text-[#A78BFA] truncate max-w-[140px]">{d.config.mcp_servers.join(', ')}</span>
              </div>
            )}
          </div>
        )}

        {/* Compact telemetry / config preview for non-agent nodes */}
        {!isAgent && d.nodeType === 'mcp_tool' && (
          <div className="bg-[#0B0F15] border border-[rgba(120,160,190,0.14)] rounded px-2 py-1 text-[10px] font-mono text-[#A78BFA] truncate">
            {d.config?.server_id || 'server'} :: {d.config?.tool_name || 'select_tool'}
          </div>
        )}

        {!isAgent && (d.config?.model || d.config?.url || d.config?.filename) && (
          <div className="bg-[#0B0F15] border border-[rgba(120,160,190,0.14)] rounded px-2 py-1 text-[10px] font-mono text-[#8291A5] truncate">
            {d.config?.model || d.config?.url || d.config?.filename}
          </div>
        )}

        {/* Duration / error footer when executed */}
        {(d.durationMs !== undefined || d.lastError) && (
          <div className="flex items-center justify-between pt-1 border-t border-[rgba(120,160,190,0.12)] font-mono text-[10px]">
            {d.durationMs !== undefined ? (
              <span className="text-[#00E5A8]">{d.durationMs} ms</span>
            ) : (
              <span />
            )}
            {d.tokens ? <span className="text-[#00C8FF]">{d.tokens} tok</span> : null}
            {d.lastError ? <span className="text-[#FF4D67] truncate max-w-[155px]">{d.lastError}</span> : null}
          </div>
        )}
      </div>

      {/* Input Handles */}
      {inputs.map((inp, idx) => {
        const topPct = ((idx + 1) / (inputs.length + 1)) * 100
        return (
          <Handle
            key={`in-${inp}`}
            type="target"
            position={Position.Left}
            id={inp}
            style={{
              top: `${topPct}%`,
              width: 10,
              height: 10,
              background: '#0B0F15',
              border: `2px solid ${meta.color}`,
            }}
            title={`Input: ${inp}`}
          />
        )
      })}

      {/* Output Handles */}
      {outputs.map((out, idx) => {
        const topPct = ((idx + 1) / (outputs.length + 1)) * 100
        return (
          <Handle
            key={`out-${out}`}
            type="source"
            position={Position.Right}
            id={out}
            style={{
              top: `${topPct}%`,
              width: 10,
              height: 10,
              background: '#0B0F15',
              border: `2px solid ${meta.color}`,
            }}
            title={`Output: ${out}`}
          />
        )
      })}
    </div>
  )
})

AgentFlowNode.displayName = 'AgentFlowNode'
