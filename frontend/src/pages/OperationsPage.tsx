import { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { CheckCircle2, Clock, HeartPulse, KeyRound, Play, ShieldCheck, Star, Trash2, Workflow } from 'lucide-react'
import { api } from '../services/api'
import { useStudioStore } from '../stores/studioStore'
import type { NavSectionId } from '../types/studio'

export function OperationsPage({ section }: { section: NavSectionId }) {
  const qc = useQueryClient()
  const loadWorkflowGraph = useStudioStore((s) => s.loadWorkflowGraph)
  const setActiveNav = useStudioStore((s) => s.setActiveNav)
  const events = useStudioStore((s) => s.events)

  const [selectedExecId, setSelectedExecId] = useState<string | null>(null)
  const [credInputs, setCredInputs] = useState<Record<string, string>>({})
  const [settingsSaved, setSettingsSaved] = useState(false)

  const { data: wfData } = useQuery({ queryKey: ['workflows'], queryFn: api.getWorkflows })
  const { data: tplData } = useQuery({ queryKey: ['templates'], queryFn: api.getTemplates })
  const { data: execData } = useQuery({ queryKey: ['executions'], queryFn: api.getExecutions, refetchInterval: 4000 })
  const { data: execDetail } = useQuery({
    queryKey: ['exec-detail', selectedExecId],
    queryFn: () => api.getExecutionDetail(selectedExecId!),
    enabled: Boolean(selectedExecId),
  })
  const { data: credData } = useQuery({ queryKey: ['credentials'], queryFn: api.getCredentials })
  const { data: telData } = useQuery({ queryKey: ['system-telemetry'], queryFn: api.getSystemTelemetry, refetchInterval: 4000 })
  const { data: runtimeCfg } = useQuery({ queryKey: ['runtime-settings'], queryFn: api.getRuntimeSettings })
  const [safetyForm, setSafetyForm] = useState<any>(null)

  const workflows = wfData?.workflows || []
  const templates = tplData?.templates || []
  const executions = execData?.executions || []

  if (section === 'workflow_templates' || section === 'saved_workflows' || section === 'recent_projects' || section === 'favorites') {
    const list =
      section === 'workflow_templates'
        ? templates.map((t: any) => ({ ...t, definition: t }))
        : section === 'favorites'
        ? workflows.filter((w: any) => w.is_favorite)
        : workflows

    return (
      <div className="flex-1 h-full overflow-y-auto bg-[#07090D] avalon-grid-bg p-5 space-y-4">
        <div className="border-b border-[rgba(120,160,190,0.18)] pb-3">
          <div className="font-mono text-[10px] tracking-[0.2em] text-[#00E5A8] uppercase">WORKFLOW STORAGE // {section.toUpperCase()}</div>
          <h1 className="font-['Space_Grotesk'] text-xl font-bold text-[#E8F0F7] flex items-center gap-2">
            <Workflow className="w-5 h-5 text-[#00E5A8]" />
            {section === 'workflow_templates' ? 'Starter Workflow Templates' : section === 'favorites' ? 'Favorite Workflows' : 'Saved Workflows & Projects'}
          </h1>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {list.map((w: any) => (
            <div key={w.workflow_id} className="tech-panel rounded-md p-4 flex flex-col justify-between space-y-3 hover:border-[#00E5A8]/45 transition-all">
              <div className="space-y-1.5">
                <div className="flex items-start justify-between gap-2">
                  <div className="text-[14px] font-semibold text-[#E8F0F7]">{w.name}</div>
                  {section !== 'workflow_templates' && (
                    <button
                      onClick={async () => {
                        await api.toggleFavorite(w.workflow_id)
                        await qc.invalidateQueries({ queryKey: ['workflows'] })
                      }}
                      className={`cursor-pointer ${w.is_favorite ? 'text-[#FFB547]' : 'text-[#8291A5]'}`}
                    >
                      <Star className={`w-4 h-4 ${w.is_favorite ? 'fill-current' : ''}`} />
                    </button>
                  )}
                </div>
                <div className="text-[11px] text-[#8291A5]">{w.description}</div>
              </div>
              <div className="flex items-center justify-between pt-2 border-t border-[rgba(120,160,190,0.14)]">
                <span className="font-mono text-[10px] text-[#00C8FF]">
                  {(w.definition?.nodes || []).length} nodes · {(w.definition?.edges || []).length} links
                </span>
                <div className="flex items-center gap-1.5">
                  {section !== 'workflow_templates' && (
                    <button
                      onClick={async () => {
                        await api.deleteWorkflow(w.workflow_id)
                        await qc.invalidateQueries({ queryKey: ['workflows'] })
                      }}
                      className="p-1.5 text-[#8291A5] hover:text-[#FF4D67] cursor-pointer"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  )}
                  <button
                    onClick={() => {
                      loadWorkflowGraph(w.definition)
                      setActiveNav('workflow_canvas')
                    }}
                    className="px-3 py-1 rounded bg-[#00E5A8] text-[#07090D] font-mono text-[10px] font-semibold flex items-center gap-1 cursor-pointer"
                  >
                    <Play className="w-3 h-3 fill-current" /> OPEN IN CANVAS
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    )
  }

  if (section === 'live_execution' || section === 'execution_history' || section === 'logs_traces') {
    return (
      <div className="flex-1 h-full overflow-y-auto bg-[#07090D] avalon-grid-bg p-5 space-y-4">
        <div className="border-b border-[rgba(120,160,190,0.18)] pb-3">
          <div className="font-mono text-[10px] tracking-[0.2em] text-[#00C8FF] uppercase">MONITORING // EXECUTION TELEMETRY</div>
          <h1 className="font-['Space_Grotesk'] text-xl font-bold text-[#E8F0F7] flex items-center gap-2">
            <Clock className="w-5 h-5 text-[#00C8FF]" />
            {section === 'logs_traces' ? 'Live Runtime Logs & Event Traces' : 'Execution History & Node Inspector'}
          </h1>
        </div>

        <div className="grid grid-cols-1 xl:grid-cols-12 gap-4">
          <div className="xl:col-span-5 tech-panel rounded-md p-3.5 space-y-2 max-h-[540px] overflow-y-auto">
            <div className="font-mono text-[10px] text-[#8291A5] uppercase">Recorded Executions</div>
            {executions.length === 0 ? (
              <div className="text-[12px] text-[#8291A5] py-8 text-center">No workflow executions recorded yet.</div>
            ) : (
              executions.map((ex: any) => (
                <div
                  key={ex.execution_id}
                  onClick={() => setSelectedExecId(ex.execution_id)}
                  className={`p-3 rounded border cursor-pointer space-y-1 ${
                    selectedExecId === ex.execution_id ? 'bg-[#151C26] border-[#00C8FF]' : 'bg-[#0B0F15] border-[rgba(120,160,190,0.16)]'
                  }`}
                >
                  <div className="flex items-center justify-between font-mono text-[11px]">
                    <span className="text-[#E8F0F7] font-semibold truncate">{ex.workflow_name}</span>
                    <span className={ex.status === 'COMPLETED' ? 'text-[#00E5A8]' : ex.status === 'FAILED' ? 'text-[#FF4D67]' : 'text-[#00C8FF]'}>
                      {ex.status}
                    </span>
                  </div>
                  <div className="flex items-center justify-between font-mono text-[10px] text-[#8291A5]">
                    <span>{ex.execution_id}</span>
                    <span>{ex.duration_ms}ms · {ex.total_tokens} tok</span>
                  </div>
                </div>
              ))
            )}
          </div>

          <div className="xl:col-span-7 tech-panel rounded-md p-4 space-y-3 max-h-[540px] overflow-y-auto">
            {section === 'logs_traces' && !execDetail ? (
              <div className="space-y-1.5 font-mono text-[11px]">
                <div className="text-[10px] text-[#00E5A8] uppercase mb-2">Live WebSocket Event Stream ({events.length})</div>
                {events.slice(-60).reverse().map((ev, i) => (
                  <div key={i} className="p-2 rounded bg-[#0B0F15] border border-[rgba(120,160,190,0.12)]">
                    <span className="text-[#8291A5]">{ev.timestamp.slice(11, 19)} </span>
                    <span className="text-[#00C8FF]">[{ev.event_type}] </span>
                    <span className="text-[#E8F0F7]">{JSON.stringify(ev.payload)}</span>
                  </div>
                ))}
              </div>
            ) : execDetail ? (
              <>
                <div className="flex items-center justify-between border-b border-[rgba(120,160,190,0.14)] pb-2">
                  <div>
                    <div className="font-mono text-[11px] text-[#00E5A8]">{execDetail.execution_id}</div>
                    <div className="text-[14px] font-semibold text-[#E8F0F7]">{execDetail.workflow_name}</div>
                  </div>
                  <span className="font-mono text-[11px] text-[#00C8FF]">{execDetail.duration_ms} ms</span>
                </div>
                <div className="space-y-2">
                  {(execDetail.nodes || []).map((n: any, idx: number) => (
                    <div key={`${n.node_id}-${idx}`} className="p-3 rounded bg-[#0B0F15] border border-[rgba(120,160,190,0.16)] space-y-1.5">
                      <div className="flex items-center justify-between font-mono text-[11px]">
                        <span className="text-[#E8F0F7] font-semibold">@{n.node_id} ({n.node_type})</span>
                        <span className={n.status === 'COMPLETED' ? 'text-[#00E5A8]' : n.status === 'FAILED' ? 'text-[#FF4D67]' : 'text-[#FFB547]'}>
                          {n.status} · {n.duration_ms}ms
                        </span>
                      </div>
                      {n.error_message && <div className="font-mono text-[10px] text-[#FF4D67]">{n.error_message}</div>}
                      <pre className="bg-[#07090D] rounded p-2 font-mono text-[10px] text-[#8291A5] max-h-28 overflow-auto">
                        {JSON.stringify(n.output, null, 2)}
                      </pre>
                    </div>
                  ))}
                </div>
              </>
            ) : (
              <div className="text-[12px] text-[#8291A5] py-10 text-center">Select an execution on the left to inspect per-node inputs, outputs, and timings.</div>
            )}
          </div>
        </div>
      </div>
    )
  }

  if (section === 'system_health') {
    const sys = telData?.system || {}
    const orch = telData?.orchestration || {}
    return (
      <div className="flex-1 h-full overflow-y-auto bg-[#07090D] avalon-grid-bg p-5 space-y-4">
        <div className="border-b border-[rgba(120,160,190,0.18)] pb-3">
          <div className="font-mono text-[10px] tracking-[0.2em] text-[#00E5A8] uppercase">SYSTEM DIAGNOSTICS // HEALTH</div>
          <h1 className="font-['Space_Grotesk'] text-xl font-bold text-[#E8F0F7] flex items-center gap-2">
            <HeartPulse className="w-5 h-5 text-[#00E5A8]" /> Runtime Health & Safety Guardrails
          </h1>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="tech-panel rounded-md p-4 space-y-2">
            <div className="font-mono text-[10px] text-[#00C8FF]">HOST RESOURCES</div>
            <div className="font-mono text-[12px]">CPU Load: <strong className="text-[#00E5A8]">{sys.cpu_percent ?? 0}%</strong></div>
            <div className="font-mono text-[12px]">RAM Usage: <strong className="text-[#00C8FF]">{sys.ram_percent ?? 0}% ({sys.ram_used_gb}/{sys.ram_total_gb} GB)</strong></div>
            <div className="font-mono text-[12px]">Disk Usage: <strong className="text-[#FFB547]">{sys.disk_percent ?? 0}%</strong></div>
          </div>
          <div className="tech-panel rounded-md p-4 space-y-2">
            <div className="font-mono text-[10px] text-[#A78BFA]">FASTMCP BUS</div>
            <div className="font-mono text-[12px]">Connected Servers: <strong className="text-[#00E5A8]">{orch.connected_mcp_servers ?? 0} / {orch.registered_mcp_servers ?? 0}</strong></div>
            <div className="font-mono text-[12px]">Available Tools: <strong className="text-[#00C8FF]">{orch.available_tools ?? 0}</strong></div>
          </div>
          <div className="tech-panel rounded-md p-4 space-y-2">
            <div className="font-mono text-[10px] text-[#FFB547]">SAFETY ENFORCEMENT</div>
            <div className="font-mono text-[11px] text-[#E8F0F7]">• RestrictedPython isolated subprocess</div>
            <div className="font-mono text-[11px] text-[#E8F0F7]">• Encrypted Fernet API Key Vault</div>
            <div className="font-mono text-[11px] text-[#E8F0F7]">• Human-in-the-Loop approval gate</div>
          </div>
        </div>
      </div>
    )
  }

  // Configuration / API Credentials / Runtime Settings
  const creds = credData?.credentials || []
  const cfg = safetyForm || runtimeCfg || {}
  return (
    <div className="flex-1 h-full overflow-y-auto bg-[#07090D] avalon-grid-bg p-5 space-y-5">
      <div className="border-b border-[rgba(120,160,190,0.18)] pb-3">
        <div className="font-mono text-[10px] tracking-[0.2em] text-[#FFB547] uppercase">SETTINGS // SECURITY & RUNTIME</div>
        <h1 className="font-['Space_Grotesk'] text-xl font-bold text-[#E8F0F7] flex items-center gap-2">
          <KeyRound className="w-5 h-5 text-[#FFB547]" /> Encrypted API Credentials & Runtime Safety
        </h1>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
        {/* Credentials Vault */}
        <div className="tech-panel rounded-md p-4 space-y-3">
          <div className="font-mono text-[11px] text-[#00E5A8] uppercase flex items-center gap-1.5">
            <ShieldCheck className="w-4 h-4" /> Encrypted Credential Vault (Fernet + SQLite)
          </div>
          <div className="text-[11px] text-[#8291A5]">Keys are encrypted at rest and never returned in plaintext to the browser.</div>
          <div className="space-y-2.5">
            {creds.map((c: any) => (
              <div key={c.key_name} className="p-3 rounded bg-[#0B0F15] border border-[rgba(120,160,190,0.16)] space-y-2">
                <div className="flex items-center justify-between font-mono text-[11px]">
                  <span className="text-[#E8F0F7] font-semibold">{c.key_name}</span>
                  <span className={c.is_set ? 'text-[#00E5A8]' : 'text-[#8291A5]'}>
                    {c.is_set ? `SET (${c.masked}) · ${c.source}` : 'NOT SET'}
                  </span>
                </div>
                <div className="flex gap-2">
                  <input
                    type="password"
                    value={credInputs[c.key_name] || ''}
                    onChange={(e) => setCredInputs((s) => ({ ...s, [c.key_name]: e.target.value }))}
                    placeholder={`Enter ${c.key_name}...`}
                    className="flex-1 bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-2.5 py-1 font-mono text-[11px]"
                  />
                  <button
                    onClick={async () => {
                      const val = credInputs[c.key_name]
                      if (!val) return
                      await api.saveCredential(c.provider, c.key_name, val)
                      setCredInputs((s) => ({ ...s, [c.key_name]: '' }))
                      await qc.invalidateQueries({ queryKey: ['credentials'] })
                    }}
                    className="px-3 py-1 rounded bg-[#00E5A8] text-[#07090D] font-mono text-[10px] font-semibold cursor-pointer"
                  >
                    SAVE
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Runtime Safety Settings */}
        <div className="tech-panel rounded-md p-4 space-y-3">
          <div className="font-mono text-[11px] text-[#00C8FF] uppercase">Runtime Safety Guardrails</div>
          <div className="grid grid-cols-2 gap-3 text-[12px]">
            <div>
              <label className="block font-mono text-[9px] text-[#8291A5] mb-1">MAX WORKFLOW DURATION (S)</label>
              <input
                type="number"
                value={cfg.max_execution_duration_sec ?? 300}
                onChange={(e) => setSafetyForm({ ...cfg, max_execution_duration_sec: parseInt(e.target.value || '300', 10) })}
                className="w-full bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-2.5 py-1.5 font-mono"
              />
            </div>
            <div>
              <label className="block font-mono text-[9px] text-[#8291A5] mb-1">MAX AGENT ITERATIONS</label>
              <input
                type="number"
                value={cfg.max_agent_iterations ?? 10}
                onChange={(e) => setSafetyForm({ ...cfg, max_agent_iterations: parseInt(e.target.value || '10', 10) })}
                className="w-full bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-2.5 py-1.5 font-mono"
              />
            </div>
            <div>
              <label className="block font-mono text-[9px] text-[#8291A5] mb-1">PYTHON TIMEOUT (S)</label>
              <input
                type="number"
                value={cfg.python_timeout_sec ?? 10}
                onChange={(e) => setSafetyForm({ ...cfg, python_timeout_sec: parseInt(e.target.value || '10', 10) })}
                className="w-full bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-2.5 py-1.5 font-mono"
              />
            </div>
            <div>
              <label className="block font-mono text-[9px] text-[#8291A5] mb-1">OLLAMA BASE URL</label>
              <input
                value={cfg.ollama_base_url ?? 'http://127.0.0.1:11434'}
                onChange={(e) => setSafetyForm({ ...cfg, ollama_base_url: e.target.value })}
                className="w-full bg-[#07090D] border border-[rgba(120,160,190,0.2)] rounded px-2.5 py-1.5 font-mono"
              />
            </div>
          </div>
          <button
            onClick={async () => {
              await api.updateRuntimeSettings(cfg)
              setSettingsSaved(true)
              window.setTimeout(() => setSettingsSaved(false), 2000)
            }}
            className="px-4 py-2 rounded bg-[#00C8FF] text-[#07090D] font-mono text-[11px] font-semibold flex items-center gap-1.5 cursor-pointer"
          >
            <CheckCircle2 className="w-3.5 h-3.5" /> {settingsSaved ? 'SETTINGS APPLIED' : 'APPLY RUNTIME SETTINGS'}
          </button>
        </div>
      </div>
    </div>
  )
}
