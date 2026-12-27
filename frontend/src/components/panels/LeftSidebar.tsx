import {
  Activity,
  Bot,
  Boxes,
  Clock,
  Code2,
  Cpu,
  Database,
  FileCode2,
  FlaskConical,
  FolderClock,
  HardDrive,
  HeartPulse,
  KeyRound,
  LayoutDashboard,
  PanelLeftClose,
  PanelLeftOpen,
  Plug,
  Settings,
  Sliders,
  Star,
  Terminal,
  Workflow,
  Wrench,
} from 'lucide-react'
import { useStudioStore } from '../../stores/studioStore'
import type { NavSectionId } from '../../types/studio'

interface NavItem {
  id: NavSectionId
  label: string
  Icon: any
}

const NAV_GROUPS: { title: string; items: NavItem[] }[] = [
  {
    title: 'WORKSPACE',
    items: [
      { id: 'command_center', label: 'Command Center', Icon: LayoutDashboard },
      { id: 'workflow_canvas', label: 'Workflow Canvas', Icon: Workflow },
      { id: 'agent_registry', label: 'Agent Registry', Icon: Bot },
      { id: 'mcp_servers', label: 'MCP Servers', Icon: Plug },
      { id: 'tool_registry', label: 'Tool Registry', Icon: Wrench },
      { id: 'model_hub', label: 'Model Hub', Icon: Cpu },
    ],
  },
  {
    title: 'DEVELOPMENT',
    items: [
      { id: 'prompt_lab', label: 'Prompt Laboratory', Icon: FlaskConical },
      { id: 'memory_manager', label: 'Memory Manager', Icon: Database },
      { id: 'workflow_templates', label: 'Workflow Templates', Icon: Boxes },
      { id: 'python_components', label: 'Python Components', Icon: Code2 },
    ],
  },
  {
    title: 'MONITORING',
    items: [
      { id: 'live_execution', label: 'Live Execution', Icon: Activity },
      { id: 'execution_history', label: 'Execution History', Icon: Clock },
      { id: 'logs_traces', label: 'Logs & Traces', Icon: Terminal },
      { id: 'system_health', label: 'System Health', Icon: HeartPulse },
    ],
  },
  {
    title: 'STORAGE',
    items: [
      { id: 'saved_workflows', label: 'Saved Workflows', Icon: HardDrive },
      { id: 'recent_projects', label: 'Recent Projects', Icon: FolderClock },
      { id: 'favorites', label: 'Favorites', Icon: Star },
    ],
  },
  {
    title: 'SETTINGS',
    items: [
      { id: 'configuration', label: 'Configuration', Icon: Settings },
      { id: 'api_credentials', label: 'API Credentials', Icon: KeyRound },
      { id: 'runtime_settings', label: 'Runtime Settings', Icon: Sliders },
    ],
  },
]

export function LeftSidebar() {
  const activeNav = useStudioStore((s) => s.activeNav)
  const collapsed = useStudioStore((s) => s.sidebarCollapsed)
  const setActiveNav = useStudioStore((s) => s.setActiveNav)
  const toggleSidebar = useStudioStore((s) => s.toggleSidebar)

  return (
    <aside
      className={`h-full shrink-0 bg-[#0B0F15] border-r border-[rgba(120,160,190,0.18)] flex flex-col transition-all duration-200 select-none ${
        collapsed ? 'w-[58px]' : 'w-[228px]'
      }`}
    >
      {/* Header */}
      <div className="h-11 px-3 flex items-center justify-between border-b border-[rgba(120,160,190,0.14)]">
        {!collapsed && (
          <div className="flex items-center gap-2 overflow-hidden">
            <FileCode2 className="w-4 h-4 text-[#00E5A8] shrink-0" />
            <span className="font-mono text-[10px] tracking-[0.18em] text-[#8291A5] uppercase truncate">
              AVALON // NAV
            </span>
          </div>
        )}
        <button
          onClick={toggleSidebar}
          title={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
          className="p-1.5 rounded hover:bg-[#151C26] text-[#8291A5] hover:text-[#00E5A8] transition-colors cursor-pointer"
        >
          {collapsed ? <PanelLeftOpen className="w-4 h-4" /> : <PanelLeftClose className="w-4 h-4" />}
        </button>
      </div>

      {/* Navigation Sections */}
      <div className="flex-1 overflow-y-auto py-2 px-2 space-y-4">
        {NAV_GROUPS.map((group) => (
          <div key={group.title}>
            {!collapsed && (
              <div className="px-2 pb-1.5 font-mono text-[9px] font-semibold tracking-[0.18em] text-[#8291A5]/70 uppercase">
                {group.title}
              </div>
            )}
            <div className="space-y-0.5">
              {group.items.map(({ id, label, Icon }) => {
                const active = activeNav === id
                return (
                  <button
                    key={id}
                    onClick={() => setActiveNav(id)}
                    title={collapsed ? label : undefined}
                    className={`w-full flex items-center gap-2.5 px-2.5 py-1.5 rounded text-[12px] transition-all cursor-pointer relative ${
                      active
                        ? 'bg-[#151C26] text-[#00E5A8] border border-[#00E5A8]/35 shadow-[0_0_12px_rgba(0,229,168,0.12)]'
                        : 'text-[#8291A5] hover:text-[#E8F0F7] hover:bg-[#10151D] border border-transparent'
                    }`}
                  >
                    <Icon className={`w-4 h-4 shrink-0 ${active ? 'text-[#00E5A8]' : ''}`} />
                    {!collapsed && <span className="truncate font-medium">{label}</span>}
                    {active && !collapsed && (
                      <span className="ml-auto w-1.5 h-1.5 rounded-full bg-[#00E5A8] shadow-[0_0_6px_#00E5A8]" />
                    )}
                  </button>
                )
              })}
            </div>
          </div>
        ))}
      </div>

      {/* Footer */}
      {!collapsed && (
        <div className="p-2.5 border-t border-[rgba(120,160,190,0.14)] bg-[#07090D]/60">
          <div className="flex items-center justify-between font-mono text-[10px] text-[#8291A5]">
            <span>NEXUS-OS HARNESS</span>
            <span className="text-[#00C8FF]">v1.0</span>
          </div>
        </div>
      )}
    </aside>
  )
}
