import { useEffect } from 'react'
import { ReactFlowProvider } from '@xyflow/react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { LeftSidebar } from './components/panels/LeftSidebar'
import { TopCommandBar } from './components/panels/TopCommandBar'
import { ArchonLiveBar } from './components/panels/ArchonLiveBar'
import { BottomConsole } from './components/panels/BottomConsole'
import { RightInspector } from './components/panels/RightInspector'
import { WorkflowCanvas } from './components/canvas/WorkflowCanvas'
import { CommandCenterPage } from './pages/CommandCenterPage'
import { McpConsolePage } from './pages/McpConsolePage'
import { AgentRegistryPage } from './pages/AgentRegistryPage'
import { DevLabsPage } from './pages/DevLabsPage'
import { OperationsPage } from './pages/OperationsPage'
import { useRuntimeWebSocket } from './hooks/useRuntimeWebSocket'
import { useStudioStore } from './stores/studioStore'
import { api } from './services/api'

export function App() {
  useRuntimeWebSocket()
  const qc = useQueryClient()

  const activeNav = useStudioStore((s) => s.activeNav)
  const canvasMaximized = useStudioStore((s) => s.canvasMaximized)
  const setCanvasMaximized = useStudioStore((s) => s.setCanvasMaximized)
  const nodes = useStudioStore((s) => s.nodes)
  const edges = useStudioStore((s) => s.edges)
  const workflowId = useStudioStore((s) => s.workflowId)
  const workflowName = useStudioStore((s) => s.workflowName)
  const workflowDescription = useStudioStore((s) => s.workflowDescription)
  const debugMode = useStudioStore((s) => s.debugMode)
  const loadWorkflowGraph = useStudioStore((s) => s.loadWorkflowGraph)
  const setSaveStatus = useStudioStore((s) => s.setSaveStatus)
  const resetExecutionStates = useStudioStore((s) => s.resetExecutionStates)
  const setActiveExecution = useStudioStore((s) => s.setActiveExecution)
  const setConsoleTab = useStudioStore((s) => s.setConsoleTab)
  const setActiveNav = useStudioStore((s) => s.setActiveNav)

  const { data: wfData } = useQuery({ queryKey: ['workflows'], queryFn: api.getWorkflows })

  // Load the default MCP Desktop workflow on initial startup
  useEffect(() => {
    if (nodes.length === 0 && wfData?.workflows?.length) {
      const preferred = wfData.workflows.find((w: any) => w.workflow_id === 'tpl_mcp_desktop') || wfData.workflows[0]
      if (preferred?.definition) {
        loadWorkflowGraph(preferred.definition)
      }
    }
  }, [wfData, nodes.length, loadWorkflowGraph])

  useEffect(() => {
    document.title = canvasMaximized
      ? 'AgentFlow Studio [MAXIMIZED]'
      : 'AgentFlow Studio // Avalon Orchestration Workstation'
  }, [canvasMaximized])

  useEffect(() => {
    const onFsChange = () => {
      if (!document.fullscreenElement && useStudioStore.getState().canvasMaximized) {
        setCanvasMaximized(false)
      }
    }
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape' && useStudioStore.getState().canvasMaximized) {
        setCanvasMaximized(false)
        if (document.fullscreenElement) {
          document.exitFullscreen().catch(() => {})
        }
      }
    }
    document.addEventListener('fullscreenchange', onFsChange)
    window.addEventListener('keydown', onKeyDown)
    return () => {
      document.removeEventListener('fullscreenchange', onFsChange)
      window.removeEventListener('keydown', onKeyDown)
    }
  }, [setCanvasMaximized])

  const serializeWorkflow = () => ({
    workflow_id: workflowId,
    name: workflowName,
    description: workflowDescription,
    nodes: nodes.map((n) => ({
      id: n.id,
      type: n.data.nodeType,
      label: n.data.label,
      category: n.data.category,
      position: n.position,
      config: n.data.config || {},
      inputs: n.data.inputs || ['input'],
      outputs: n.data.outputs || ['output'],
    })),
    edges: edges.map((e) => ({
      id: e.id,
      source: e.source,
      target: e.target,
      sourceHandle: e.sourceHandle || null,
      targetHandle: e.targetHandle || null,
    })),
  })

  const handleSave = async () => {
    setSaveStatus('SAVING')
    await api.saveWorkflow(serializeWorkflow())
    setSaveStatus('SAVED')
    await qc.invalidateQueries({ queryKey: ['workflows'] })
  }

  const handleRun = async () => {
    resetExecutionStates()
    setConsoleTab('logs')
    setActiveNav('workflow_canvas')
    const wf = serializeWorkflow()
    await api.saveWorkflow(wf)
    setSaveStatus('SAVED')
    const res = await api.startExecution({ workflow: wf, inputs: {}, debug_mode: debugMode })
    setActiveExecution(res.execution_id, 'RUNNING')
  }

  const handleExportJson = () => {
    const blob = new Blob([JSON.stringify(serializeWorkflow(), null, 2)], { type: 'application/json' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `${workflowId || 'workflow'}.json`
    a.click()
    URL.revokeObjectURL(url)
  }

  const handleImportJson = (jsonText: string) => {
    try {
      const parsed = JSON.parse(jsonText)
      loadWorkflowGraph(parsed)
      setActiveNav('workflow_canvas')
    } catch (e: any) {
      alert(`Invalid workflow JSON: ${e.message}`)
    }
  }

  const renderMainContent = () => {
    if (activeNav === 'workflow_canvas') {
      return (
        <div className="flex-1 flex overflow-hidden">
          <ReactFlowProvider>
            <WorkflowCanvas onRun={handleRun} />
          </ReactFlowProvider>
          {!canvasMaximized && <RightInspector />}
        </div>
      )
    }
    if (activeNav === 'command_center') return <CommandCenterPage />
    if (activeNav === 'mcp_servers') return <McpConsolePage mode="servers" />
    if (activeNav === 'tool_registry') return <McpConsolePage mode="tools" />
    if (activeNav === 'agent_registry') return <AgentRegistryPage />
    if (activeNav === 'prompt_lab' || activeNav === 'memory_manager' || activeNav === 'python_components' || activeNav === 'model_hub') {
      return <DevLabsPage section={activeNav} />
    }
    return <OperationsPage section={activeNav} />
  }

  return (
    <div className="w-screen h-screen flex flex-col bg-[#07090D] text-[#E8F0F7] overflow-hidden">
      {!canvasMaximized && (
        <>
          <TopCommandBar
            onRun={handleRun}
            onSave={handleSave}
            onExportJson={handleExportJson}
            onImportJson={handleImportJson}
          />
          <ArchonLiveBar />
        </>
      )}
      <div className="flex-1 flex overflow-hidden">
        {!canvasMaximized && <LeftSidebar />}
        <main className="flex-1 flex flex-col overflow-hidden">
          {renderMainContent()}
          {!canvasMaximized && <BottomConsole />}
        </main>
      </div>
    </div>
  )
}

export default App
