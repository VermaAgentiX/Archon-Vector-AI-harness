import { useEffect, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Activity, Bot, Cpu, Database, HardDrive, Plug, Workflow, Zap } from 'lucide-react'
import { Area, AreaChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { api } from '../services/api'
import { useStudioStore } from '../stores/studioStore'

export function CommandCenterPage() {
  const setActiveNav = useStudioStore((s) => s.setActiveNav)
  const executionStatus = useStudioStore((s) => s.executionStatus)
  const [samples, setSamples] = useState<{ t: string; cpu: number; ram: number }[]>([])

  const { data } = useQuery({
    queryKey: ['system-telemetry'],
    queryFn: api.getSystemTelemetry,
    refetchInterval: 3000,
  })

  useEffect(() => {
    if (!data?.system) return
    const label = new Date().toLocaleTimeString([], { hour12: false, hour: '2-digit', minute: '2-digit', second: '2-digit' })
    setSamples((prev) => [...prev.slice(-19), { t: label, cpu: data.system.cpu_percent, ram: data.system.ram_percent }])
  }, [data])

  const sys = data?.system || {}
  const orch = data?.orchestration || {}

  const kpis = [
    { label: 'TOTAL AGENTS', value: orch.total_agents ?? 0, sub: `${orch.active_agents ?? 0} active`, color: '#00E5A8', Icon: Bot },
    { label: 'MCP SERVERS', value: `${orch.connected_mcp_servers ?? 0} / ${orch.registered_mcp_servers ?? 0}`, sub: `${orch.available_tools ?? 0} tools live`, color: '#A78BFA', Icon: Plug },
    { label: 'WORKFLOWS', value: orch.total_workflows ?? 0, sub: `${orch.active_workflows ?? 0} running`, color: '#00C8FF', Icon: Workflow },
    { label: 'EXECUTIONS', value: orch.completed_executions ?? 0, sub: `${orch.failed_executions ?? 0} failed · ${orch.avg_execution_ms ?? 0}ms avg`, color: '#FFB547', Icon: Zap },
    { label: 'TOKENS USED', value: orch.total_tokens ?? 0, sub: 'real provider usage', color: '#00C8FF', Icon: Cpu },
    { label: 'HOST CPU / RAM', value: `${sys.cpu_percent ?? 0}%`, sub: `${sys.ram_used_gb ?? 0} / ${sys.ram_total_gb ?? 0} GB`, color: '#00E5A8', Icon: Activity },
  ]

  const isRunning = executionStatus === 'RUNNING'

  return (
    <div className="flex-1 h-full overflow-y-auto bg-[#07090D] avalon-grid-bg p-5 space-y-5">
      {/* Header Banner */}
      <div className="flex flex-wrap items-center justify-between gap-4 border-b border-[rgba(120,160,190,0.18)] pb-4">
        <div>
          <div className="font-mono text-[10px] tracking-[0.22em] text-[#00E5A8] uppercase">
            SYS.ONLINE // AVALON COMMAND DECK
          </div>
          <h1 className="font-['Space_Grotesk'] text-2xl font-bold text-[#E8F0F7] tracking-tight mt-0.5">
            AgentFlow Studio Command Center
          </h1>
          <div className="font-mono text-[11px] text-[#8291A5] mt-1">
            HOST: {sys.hostname || 'local'} · OS: {sys.os || 'Windows'} · DISK: {sys.disk_percent ?? 0}%
            {sys.gpu ? ` · GPU: ${sys.gpu.name} (${sys.gpu.util_percent}%)` : ''}
          </div>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={() => setActiveNav('workflow_canvas')}
            className="px-3.5 py-2 rounded bg-[#00E5A8] text-[#07090D] font-mono text-[11px] font-semibold cursor-pointer hover:bg-[#00E5A8]/90"
          >
            OPEN WORKFLOW CANVAS
          </button>
          <button
            onClick={() => setActiveNav('mcp_servers')}
            className="px-3.5 py-2 rounded tech-panel text-[#00C8FF] font-mono text-[11px] cursor-pointer hover:border-[#00C8FF]/50"
          >
            MCP CONSOLE
          </button>
        </div>
      </div>

      {/* KPI Row */}
      <div className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-6 gap-3">
        {kpis.map(({ label, value, sub, color, Icon }) => (
          <div key={label} className="tech-panel rounded-md p-3.5 space-y-1.5">
            <div className="flex items-center justify-between">
              <span className="font-mono text-[9px] tracking-[0.14em] text-[#8291A5]">{label}</span>
              <Icon className="w-3.5 h-3.5" style={{ color }} />
            </div>
            <div className="font-mono text-xl font-bold text-[#E8F0F7]">{value}</div>
            <div className="font-mono text-[10px] text-[#8291A5] truncate">{sub}</div>
          </div>
        ))}
      </div>

      {/* Main Grid: Central Orchestration Topology + Live Resource Chart */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-4">
        {/* Central Orchestration Topology */}
        <div className="xl:col-span-7 tech-panel rounded-md p-4 flex flex-col">
          <div className="flex items-center justify-between mb-3">
            <div>
              <div className="font-mono text-[10px] text-[#00C8FF] tracking-[0.15em] uppercase">
                Central Agent Orchestration Topology
              </div>
              <div className="text-[12px] text-[#8291A5]">Live Avalon hub-and-spoke routing architecture</div>
            </div>
            <span
              className={`px-2 py-0.5 rounded font-mono text-[10px] border ${
                isRunning
                  ? 'text-[#00E5A8] border-[#00E5A8]/40 bg-[#00E5A8]/10'
                  : 'text-[#8291A5] border-[rgba(120,160,190,0.2)] bg-[#0B0F15]'
              }`}
            >
              RUNTIME: {executionStatus}
            </span>
          </div>

          <div className="flex-1 min-h-[290px] bg-[#07090D]/80 border border-[rgba(120,160,190,0.14)] rounded p-3 flex items-center justify-center">
            <svg viewBox="0 0 760 320" className="w-full h-full max-h-[300px]">
              <defs>
                <filter id="glow-teal" x="-20%" y="-20%" width="140%" height="140%">
                  <feGaussianBlur stdDeviation="3" result="blur" />
                  <feComposite in="SourceGraphic" in2="blur" operator="over" />
                </filter>
              </defs>

              {/* Connecting lines from User Input -> Orchestrator -> 5 Subsystems */}
              <path d="M 130 160 L 255 160" stroke="#00C8FF" strokeWidth="2" strokeDasharray={isRunning ? '6 4' : undefined} />
              <path id="p1" d="M 395 160 C 460 160, 470 46, 535 46" fill="none" stroke="#00C8FF" strokeWidth="1.6" opacity="0.7" />
              <path id="p2" d="M 395 160 C 460 160, 470 103, 535 103" fill="none" stroke="#38BDF8" strokeWidth="1.6" opacity="0.7" />
              <path id="p3" d="M 395 160 L 535 160" fill="none" stroke="#A78BFA" strokeWidth="1.8" opacity="0.85" />
              <path id="p4" d="M 395 160 C 460 160, 470 217, 535 217" fill="none" stroke="#00E5A8" strokeWidth="1.6" opacity="0.7" />
              <path id="p5" d="M 395 160 C 460 160, 470 274, 535 274" fill="none" stroke="#FFB547" strokeWidth="1.6" opacity="0.7" />

              {isRunning && (
                <>
                  <circle r="3.5" fill="#00E5A8"><animateMotion dur="1.1s" repeatCount="indefinite"><mpath href="#p1" /></animateMotion></circle>
                  <circle r="3.5" fill="#A78BFA"><animateMotion dur="0.9s" repeatCount="indefinite"><mpath href="#p3" /></animateMotion></circle>
                  <circle r="3.5" fill="#00C8FF"><animateMotion dur="1.3s" repeatCount="indefinite"><mpath href="#p4" /></animateMotion></circle>
                </>
              )}

              {/* User Input Node */}
              <g transform="translate(15, 130)">
                <rect width="115" height="60" rx="6" fill="#10151D" stroke="#00C8FF" strokeWidth="1.3" />
                <text x="57" y="25" textAnchor="middle" fill="#8291A5" fontSize="9" fontFamily="JetBrains Mono">OPERATOR</text>
                <text x="57" y="43" textAnchor="middle" fill="#E8F0F7" fontSize="11" fontWeight="600" fontFamily="Inter">USER INPUT</text>
              </g>

              {/* Central Orchestrator Octagon/Card */}
              <g transform="translate(255, 112)">
                <rect width="140" height="96" rx="8" fill="#151C26" stroke="#00E5A8" strokeWidth="1.8" filter="url(#glow-teal)" />
                <circle cx="70" cy="34" r="14" fill="#07090D" stroke="#00E5A8" strokeWidth="1.5" />
                <circle cx="70" cy="34" r="5" fill="#00E5A8" />
                <text x="70" y="64" textAnchor="middle" fill="#E8F0F7" fontSize="11" fontWeight="700" fontFamily="Space Grotesk">AI ORCHESTRATOR</text>
                <text x="70" y="80" textAnchor="middle" fill="#00E5A8" fontSize="9" fontFamily="JetBrains Mono">
                  {orch.active_workflows ? `${orch.active_workflows} ACTIVE RUN` : 'STANDBY READY'}
                </text>
              </g>

              {/* 5 Subsystem Targets */}
              {[
                { y: 24, label: 'REASONING ENGINE', sub: 'Gemini · OpenAI · Claude · Ollama', color: '#00C8FF' },
                { y: 81, label: 'MEMORY SYSTEM', sub: 'SQLite Vector & Conversation Store', color: '#38BDF8' },
                { y: 138, label: 'MCP TOOL BUS', sub: `${orch.connected_mcp_servers ?? 0} servers · ${orch.available_tools ?? 0} tools`, color: '#A78BFA' },
                { y: 195, label: 'EXECUTION AGENTS', sub: `${orch.total_agents ?? 0} registered agents`, color: '#00E5A8' },
                { y: 252, label: 'EXTERNAL APPS', sub: 'NEXUS-OS · Workspace · HTTP', color: '#FFB547' },
              ].map((item) => (
                <g key={item.label} transform={`translate(535, ${item.y})`}>
                  <rect width="210" height="44" rx="5" fill="#10151D" stroke={item.color} strokeOpacity="0.55" strokeWidth="1.2" />
                  <text x="12" y="18" fill={item.color} fontSize="10" fontWeight="600" fontFamily="JetBrains Mono">{item.label}</text>
                  <text x="12" y="33" fill="#8291A5" fontSize="9.5" fontFamily="Inter">{item.sub}</text>
                </g>
              ))}
            </svg>
          </div>
        </div>

        {/* Live Telemetry Chart */}
        <div className="xl:col-span-5 tech-panel rounded-md p-4 flex flex-col">
          <div className="flex items-center justify-between mb-3">
            <div>
              <div className="font-mono text-[10px] text-[#00E5A8] tracking-[0.15em] uppercase">
                Workstation Telemetry (Live psutil)
              </div>
              <div className="text-[12px] text-[#8291A5]">Real-time CPU & Memory load sampled every 3s</div>
            </div>
            <HardDrive className="w-4 h-4 text-[#8291A5]" />
          </div>

          <div className="flex-1 min-h-[240px]">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={samples}>
                <XAxis dataKey="t" stroke="#8291A5" fontSize={10} tickLine={false} />
                <YAxis domain={[0, 100]} stroke="#8291A5" fontSize={10} tickLine={false} unit="%" />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#10151D',
                    border: '1px solid rgba(120,160,190,0.28)',
                    borderRadius: 6,
                    fontSize: 11,
                  }}
                />
                <Area type="monotone" dataKey="cpu" name="CPU %" stroke="#00E5A8" fill="#00E5A8" fillOpacity={0.18} strokeWidth={2} />
                <Area type="monotone" dataKey="ram" name="RAM %" stroke="#00C8FF" fill="#00C8FF" fillOpacity={0.12} strokeWidth={2} />
              </AreaChart>
            </ResponsiveContainer>
          </div>

          {/* Hardware Gauge Bars */}
          <div className="grid grid-cols-3 gap-2 pt-3 border-t border-[rgba(120,160,190,0.14)] mt-2">
            <div className="bg-[#0B0F15] rounded p-2">
              <div className="font-mono text-[9px] text-[#8291A5]">CPU</div>
              <div className="font-mono text-sm font-semibold text-[#00E5A8]">{sys.cpu_percent ?? 0}%</div>
            </div>
            <div className="bg-[#0B0F15] rounded p-2">
              <div className="font-mono text-[9px] text-[#8291A5]">MEMORY</div>
              <div className="font-mono text-sm font-semibold text-[#00C8FF]">{sys.ram_percent ?? 0}%</div>
            </div>
            <div className="bg-[#0B0F15] rounded p-2">
              <div className="font-mono text-[9px] text-[#8291A5]">DISK</div>
              <div className="font-mono text-sm font-semibold text-[#FFB547]">{sys.disk_percent ?? 0}%</div>
            </div>
          </div>
        </div>
      </div>

      {/* Quick Jump Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
        <button
          onClick={() => setActiveNav('agent_registry')}
          className="tech-panel rounded-md p-3.5 text-left hover:border-[#00E5A8]/45 transition-all cursor-pointer flex items-center gap-3"
        >
          <Bot className="w-5 h-5 text-[#00E5A8]" />
          <div>
            <div className="text-[13px] font-semibold text-[#E8F0F7]">Agent Registry</div>
            <div className="text-[11px] text-[#8291A5]">Configure & test autonomous agents</div>
          </div>
        </button>
        <button
          onClick={() => setActiveNav('prompt_lab')}
          className="tech-panel rounded-md p-3.5 text-left hover:border-[#00C8FF]/45 transition-all cursor-pointer flex items-center gap-3"
        >
          <Database className="w-5 h-5 text-[#00C8FF]" />
          <div>
            <div className="text-[13px] font-semibold text-[#E8F0F7]">Prompt & Memory Labs</div>
            <div className="text-[11px] text-[#8291A5]">Test prompt templates & inspect vector store</div>
          </div>
        </button>
        <button
          onClick={() => setActiveNav('execution_history')}
          className="tech-panel rounded-md p-3.5 text-left hover:border-[#FFB547]/45 transition-all cursor-pointer flex items-center gap-3"
        >
          <Activity className="w-5 h-5 text-[#FFB547]" />
          <div>
            <div className="text-[13px] font-semibold text-[#E8F0F7]">Execution History & Traces</div>
            <div className="text-[11px] text-[#8291A5]">Audit past workflow runs & node latencies</div>
          </div>
        </button>
      </div>
    </div>
  )
}
