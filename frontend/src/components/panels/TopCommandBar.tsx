import { useState } from 'react'
import {
  Bell,
  Bug,
  Check,
  Download,
  Pause,
  Play,
  Redo2,
  Rocket,
  Save,
  Settings,
  Square,
  StepForward,
  Undo2,
  Upload,
  User,
} from 'lucide-react'
import { useStudioStore } from '../../stores/studioStore'
import { api } from '../../services/api'

interface TopCommandBarProps {
  onRun: () => void
  onSave: () => void
  onExportJson: () => void
  onImportJson: (jsonText: string) => void
}

export function TopCommandBar({ onRun, onSave, onExportJson, onImportJson }: TopCommandBarProps) {
  const workflowName = useStudioStore((s) => s.workflowName)
  const setWorkflowMeta = useStudioStore((s) => s.setWorkflowMeta)
  const saveStatus = useStudioStore((s) => s.saveStatus)
  const wsConnected = useStudioStore((s) => s.wsConnected)
  const backendOnline = useStudioStore((s) => s.backendOnline)
  const selectedProvider = useStudioStore((s) => s.selectedProvider)
  const selectedModel = useStudioStore((s) => s.selectedModel)
  const setSelectedModel = useStudioStore((s) => s.setSelectedModel)
  const activeExecutionId = useStudioStore((s) => s.activeExecutionId)
  const executionStatus = useStudioStore((s) => s.executionStatus)
  const debugMode = useStudioStore((s) => s.debugMode)
  const setDebugMode = useStudioStore((s) => s.setDebugMode)
  const undo = useStudioStore((s) => s.undo)
  const redo = useStudioStore((s) => s.redo)
  const historyPast = useStudioStore((s) => s.historyPast)
  const historyFuture = useStudioStore((s) => s.historyFuture)
  const notifications = useStudioStore((s) => s.notifications)
  const setActiveNav = useStudioStore((s) => s.setActiveNav)

  const [showNotifs, setShowNotifs] = useState(false)
  const isRunning = executionStatus === 'RUNNING'
  const isPaused = executionStatus === 'PAUSED'

  const handleStop = async () => {
    if (activeExecutionId) await api.cancelExecution(activeExecutionId)
  }

  const handlePauseResume = async () => {
    if (!activeExecutionId) return
    if (isPaused) await api.resumeExecution(activeExecutionId)
    else await api.pauseExecution(activeExecutionId)
  }

  const handleStep = async () => {
    if (activeExecutionId) await api.stepExecution(activeExecutionId)
  }

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    const reader = new FileReader()
    reader.onload = () => {
      if (typeof reader.result === 'string') onImportJson(reader.result)
    }
    reader.readAsText(file)
    e.target.value = ''
  }

  return (
    <header className="h-12 shrink-0 bg-[#0B0F15] border-b border-[rgba(120,160,190,0.18)] px-3 flex items-center justify-between gap-3 select-none relative z-30">
      {/* Left: Brand + Workspace + Workflow Name */}
      <div className="flex items-center gap-2.5 min-w-0 flex-1 overflow-hidden">
        <div
          onClick={() => setActiveNav('command_center')}
          className="flex items-center gap-2 cursor-pointer group shrink-0"
        >
          <div className="w-7 h-7 rounded bg-[#10151D] border border-[#00E5A8]/45 flex items-center justify-center shadow-[0_0_12px_rgba(0,229,168,0.18)]">
            <Rocket className="w-4 h-4 text-[#00E5A8]" />
          </div>
          <div className="leading-none hidden sm:block">
            <div className="font-['Space_Grotesk'] font-bold text-[13px] tracking-wide text-[#E8F0F7]">
              AGENTFLOW <span className="text-[#00E5A8]">STUDIO</span>
            </div>
            <div className="font-mono text-[9px] text-[#8291A5] tracking-widest">AVALON // ORCHESTRATOR</div>
          </div>
        </div>

        <div className="h-5 w-px bg-[rgba(120,160,190,0.2)] hidden md:block shrink-0" />

        <div className="flex items-center gap-2 min-w-0 flex-1">
          <span className="hidden 2xl:inline-block shrink-0 px-1.5 py-0.5 rounded bg-[#10151D] border border-[rgba(120,160,190,0.18)] font-mono text-[10px] text-[#00C8FF]">
            WS://NEXUS
          </span>
          <input
            value={workflowName}
            onChange={(e) => setWorkflowMeta(e.target.value)}
            aria-label="Workflow name"
            className="bg-transparent border border-transparent hover:border-[rgba(120,160,190,0.22)] focus:border-[#00E5A8]/60 rounded px-2 py-1 text-[12px] font-medium text-[#E8F0F7] outline-none min-w-[90px] flex-1 max-w-[200px] truncate"
          />
          <span
            className={`shrink-0 font-mono text-[10px] px-1.5 py-0.5 rounded border ${
              saveStatus === 'SAVED'
                ? 'text-[#00E5A8] border-[#00E5A8]/30 bg-[#00E5A8]/10'
                : 'text-[#FFB547] border-[#FFB547]/30 bg-[#FFB547]/10'
            }`}
          >
            {saveStatus === 'SAVED' ? (
              <span className="inline-flex items-center gap-1">
                <Check className="w-2.5 h-2.5" /> SAVED
              </span>
            ) : (
              saveStatus
            )}
          </span>
        </div>
      </div>

      {/* Center: Execution Transport Controls */}
      <div className="flex items-center gap-1.5 bg-[#10151D] border border-[rgba(120,160,190,0.18)] rounded-md px-2 py-1">
        <button
          onClick={onRun}
          disabled={isRunning}
          className="flex items-center gap-1.5 px-3 py-1 rounded bg-[#00E5A8] hover:bg-[#00E5A8]/90 disabled:opacity-45 text-[#07090D] font-mono text-[11px] font-semibold tracking-wide transition-all cursor-pointer shadow-[0_0_14px_rgba(0,229,168,0.28)]"
        >
          <Play className="w-3.5 h-3.5 fill-current" />
          <span>{isRunning ? 'RUNNING' : 'RUN'}</span>
        </button>

        <button
          onClick={handlePauseResume}
          disabled={!isRunning && !isPaused}
          title={isPaused ? 'Resume execution' : 'Pause execution'}
          className="p-1.5 rounded hover:bg-[#151C26] disabled:opacity-30 text-[#FFB547] transition-colors cursor-pointer"
        >
          <Pause className="w-3.5 h-3.5" />
        </button>

        <button
          onClick={handleStop}
          disabled={!isRunning && !isPaused}
          title="Stop execution"
          className="p-1.5 rounded hover:bg-[#151C26] disabled:opacity-30 text-[#FF4D67] transition-colors cursor-pointer"
        >
          <Square className="w-3.5 h-3.5 fill-current" />
        </button>

        {debugMode && (
          <button
            onClick={handleStep}
            disabled={!isRunning}
            title="Step forward in debug mode"
            className="p-1.5 rounded hover:bg-[#151C26] disabled:opacity-30 text-[#00C8FF] transition-colors cursor-pointer"
          >
            <StepForward className="w-3.5 h-3.5" />
          </button>
        )}

        <div className="h-4 w-px bg-[rgba(120,160,190,0.2)] mx-0.5" />

        <button
          onClick={() => setDebugMode(!debugMode)}
          title="Toggle Debug Step Mode"
          className={`flex items-center gap-1 px-2 py-1 rounded font-mono text-[10px] border transition-colors cursor-pointer ${
            debugMode
              ? 'bg-[#00C8FF]/15 text-[#00C8FF] border-[#00C8FF]/40'
              : 'text-[#8291A5] border-transparent hover:text-[#E8F0F7]'
          }`}
        >
          <Bug className="w-3 h-3" />
          <span className="hidden sm:inline">DEBUG</span>
        </button>

        <button
          onClick={undo}
          disabled={historyPast.length === 0}
          title="Undo"
          className="p-1.5 rounded hover:bg-[#151C26] disabled:opacity-30 text-[#8291A5] hover:text-[#E8F0F7] cursor-pointer"
        >
          <Undo2 className="w-3.5 h-3.5" />
        </button>
        <button
          onClick={redo}
          disabled={historyFuture.length === 0}
          title="Redo"
          className="p-1.5 rounded hover:bg-[#151C26] disabled:opacity-30 text-[#8291A5] hover:text-[#E8F0F7] cursor-pointer"
        >
          <Redo2 className="w-3.5 h-3.5" />
        </button>

        <div className="h-4 w-px bg-[rgba(120,160,190,0.2)] mx-0.5" />

        <button
          onClick={onSave}
          title="Save workflow"
          className="p-1.5 rounded hover:bg-[#151C26] text-[#8291A5] hover:text-[#00E5A8] cursor-pointer"
        >
          <Save className="w-3.5 h-3.5" />
        </button>
        <button
          onClick={onExportJson}
          title="Export workflow JSON"
          className="p-1.5 rounded hover:bg-[#151C26] text-[#8291A5] hover:text-[#00C8FF] cursor-pointer"
        >
          <Download className="w-3.5 h-3.5" />
        </button>
        <label title="Import workflow JSON" className="p-1.5 rounded hover:bg-[#151C26] text-[#8291A5] hover:text-[#00C8FF] cursor-pointer">
          <Upload className="w-3.5 h-3.5" />
          <input type="file" accept=".json" onChange={handleFileUpload} className="hidden" />
        </label>
      </div>

      {/* Right: Runtime Link Status + Default Model + Notifications + Settings */}
      <div className="flex items-center gap-2.5 shrink-0 justify-end">
        {/* Default Model Selector */}
        <select
          value={`${selectedProvider}:${selectedModel}`}
          onChange={(e) => {
            const [p, m] = e.target.value.split(':')
            setSelectedModel(p, m)
          }}
          className="hidden xl:block bg-[#10151D] border border-[rgba(120,160,190,0.2)] rounded px-2 py-1 font-mono text-[10px] text-[#E8F0F7] outline-none"
        >
          <option value="gemini:gemini-2.5-flash">gemini / gemini-2.5-flash</option>
          <option value="gemini:gemini-2.5-pro">gemini / gemini-2.5-pro</option>
          <option value="openai:gpt-4o-mini">openai / gpt-4o-mini</option>
          <option value="anthropic:claude-3-5-sonnet-latest">anthropic / claude-3-5-sonnet</option>
          <option value="ollama:llama3.2">ollama / llama3.2 (local)</option>
        </select>

        {/* Runtime WS indicator */}
        <div className="flex items-center gap-1.5 px-2 py-1 rounded bg-[#10151D] border border-[rgba(120,160,190,0.18)] font-mono text-[10px]">
          <span
            className={`w-2 h-2 rounded-full ${
              wsConnected && backendOnline
                ? 'bg-[#00E5A8] shadow-[0_0_8px_#00E5A8]'
                : 'bg-[#FF4D67] shadow-[0_0_8px_#FF4D67]'
            }`}
          />
          <span className="text-[#8291A5] hidden sm:inline">
            {wsConnected ? 'UPLINK LIVE' : 'OFFLINE'}
          </span>
        </div>

        {/* Notifications */}
        <div className="relative">
          <button
            onClick={() => setShowNotifs((v) => !v)}
            className="p-1.5 rounded bg-[#10151D] border border-[rgba(120,160,190,0.18)] text-[#8291A5] hover:text-[#E8F0F7] relative cursor-pointer"
          >
            <Bell className="w-3.5 h-3.5" />
            {notifications.length > 0 && (
              <span className="absolute -top-1 -right-1 w-3.5 h-3.5 rounded-full bg-[#FF4D67] text-[9px] font-mono text-white flex items-center justify-center">
                {notifications.length}
              </span>
            )}
          </button>
          {showNotifs && (
            <div className="absolute right-0 mt-2 w-80 tech-panel rounded-md shadow-2xl p-2.5 z-50 space-y-1.5">
              <div className="font-mono text-[10px] text-[#8291A5] uppercase tracking-wider pb-1 border-b border-[rgba(120,160,190,0.15)]">
                Runtime Notifications
              </div>
              {notifications.length === 0 ? (
                <div className="text-[11px] text-[#8291A5] py-3 text-center">No runtime alerts.</div>
              ) : (
                notifications.slice(0, 6).map((n) => (
                  <div key={n.id} className="p-2 rounded bg-[#0B0F15] border border-[rgba(120,160,190,0.14)] text-[11px]">
                    <div className="font-mono text-[10px] text-[#FFB547]">{n.title}</div>
                    <div className="text-[#E8F0F7] mt-0.5 break-words">{n.message}</div>
                  </div>
                ))
              )}
            </div>
          )}
        </div>

        <button
          onClick={() => setActiveNav('api_credentials')}
          title="Settings & API Credentials"
          className="p-1.5 rounded bg-[#10151D] border border-[rgba(120,160,190,0.18)] text-[#8291A5] hover:text-[#00E5A8] cursor-pointer"
        >
          <Settings className="w-3.5 h-3.5" />
        </button>

        <div className="w-7 h-7 rounded-full bg-[#151C26] border border-[#00C8FF]/40 flex items-center justify-center text-[#00C8FF]" title="Operator Profile">
          <User className="w-3.5 h-3.5" />
        </div>
      </div>
    </header>
  )
}
