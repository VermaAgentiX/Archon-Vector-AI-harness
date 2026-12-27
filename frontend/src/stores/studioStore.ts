import { create } from 'zustand'
import type { Edge, Node } from '@xyflow/react'
import type { NavSectionId, NodeExecutionState, RuntimeEvent, StudioNodeData } from '../types/studio'

interface HistorySnapshot {
  nodes: Node<StudioNodeData>[]
  edges: Edge[]
}

interface StudioState {
  activeNav: NavSectionId
  sidebarCollapsed: boolean
  consoleOpen: boolean
  consoleTab: 'logs' | 'events' | 'tools' | 'errors' | 'performance' | 'terminal'
  inspectorOpen: boolean
  canvasMaximized: boolean
  wsConnected: boolean
  backendOnline: boolean

  workflowId: string
  workflowName: string
  workflowDescription: string
  saveStatus: 'SAVED' | 'UNSAVED' | 'SAVING'
  selectedProvider: string
  selectedModel: string

  nodes: Node<StudioNodeData>[]
  edges: Edge[]
  selectedNodeId: string | null
  historyPast: HistorySnapshot[]
  historyFuture: HistorySnapshot[]

  activeExecutionId: string | null
  executionStatus: 'IDLE' | 'RUNNING' | 'PAUSED' | 'COMPLETED' | 'FAILED' | 'CANCELLED'
  debugMode: boolean
  activeEdgeIds: Record<string, boolean>
  pendingApproval: { executionId: string; nodeId: string; prompt: string; proposal: any } | null

  events: RuntimeEvent[]
  notifications: { id: string; title: string; message: string; level: string; ts: string }[]
  archonActivity: {
    tool_name: string
    stage: string
    source: string
    params: Record<string, any>
    result: any
    duration_ms: number
    error: string
    ts: string
  } | null

  setActiveNav: (nav: NavSectionId) => void
  toggleSidebar: () => void
  setConsoleOpen: (open: boolean) => void
  setConsoleTab: (tab: StudioState['consoleTab']) => void
  setInspectorOpen: (open: boolean) => void
  setCanvasMaximized: (maximized: boolean) => void
  toggleCanvasMaximized: () => void
  setConnectionState: (ws: boolean, backend: boolean) => void
  setSelectedModel: (provider: string, model: string) => void
  setDebugMode: (debug: boolean) => void

  loadWorkflowGraph: (wf: {
    workflow_id: string
    name: string
    description?: string
    nodes: any[]
    edges: any[]
  }) => void
  setWorkflowMeta: (name: string, description?: string) => void
  setSaveStatus: (status: StudioState['saveStatus']) => void
  setNodes: (nodes: Node<StudioNodeData>[]) => void
  setEdges: (edges: Edge[]) => void
  pushHistory: () => void
  undo: () => void
  redo: () => void
  selectNode: (id: string | null) => void
  updateNodeConfig: (nodeId: string, config: Record<string, any>, label?: string) => void
  setNodeRuntimeState: (nodeId: string, status: NodeExecutionState, patch?: Partial<StudioNodeData>) => void
  resetExecutionStates: () => void
  setActiveExecution: (executionId: string | null, status: StudioState['executionStatus']) => void
  setActiveEdge: (edgeId: string, active: boolean) => void
  setPendingApproval: (approval: StudioState['pendingApproval']) => void
  setArchonActivity: (activity: StudioState['archonActivity']) => void
  pushEvent: (evt: RuntimeEvent) => void
  setInitialEvents: (evts: RuntimeEvent[]) => void
  clearEvents: () => void
}

export const useStudioStore = create<StudioState>((set, get) => ({
  activeNav: 'workflow_canvas',
  sidebarCollapsed: false,
  consoleOpen: true,
  consoleTab: 'logs',
  inspectorOpen: true,
  canvasMaximized: false,
  wsConnected: false,
  backendOnline: false,

  workflowId: 'tpl_mcp_desktop',
  workflowName: '02 // MCP Desktop & Telemetry Assistant',
  workflowDescription: '',
  saveStatus: 'SAVED',
  selectedProvider: 'gemini',
  selectedModel: 'gemini-2.5-flash',

  nodes: [],
  edges: [],
  selectedNodeId: null,
  historyPast: [],
  historyFuture: [],

  activeExecutionId: null,
  executionStatus: 'IDLE',
  debugMode: false,
  activeEdgeIds: {},
  pendingApproval: null,

  events: [],
  notifications: [],
  archonActivity: null,

  setActiveNav: (activeNav) => set({ activeNav }),
  toggleSidebar: () => set((s) => ({ sidebarCollapsed: !s.sidebarCollapsed })),
  setConsoleOpen: (consoleOpen) => set({ consoleOpen }),
  setConsoleTab: (consoleTab) => set({ consoleTab, consoleOpen: true }),
  setInspectorOpen: (inspectorOpen) => set({ inspectorOpen }),
  setCanvasMaximized: (canvasMaximized) => set({ canvasMaximized }),
  toggleCanvasMaximized: () => set((s) => ({ canvasMaximized: !s.canvasMaximized })),
  setConnectionState: (wsConnected, backendOnline) => set({ wsConnected, backendOnline }),
  setSelectedModel: (selectedProvider, selectedModel) => set({ selectedProvider, selectedModel }),
  setDebugMode: (debugMode) => set({ debugMode }),

  loadWorkflowGraph: (wf) => {
    const rfNodes: Node<StudioNodeData>[] = (wf.nodes || []).map((n: any) => ({
      id: n.id,
      type: 'agentflowNode',
      position: n.position || { x: 100, y: 100 },
      data: {
        label: n.label || n.type,
        nodeType: n.type,
        category: n.category || 'general',
        description: n.description || '',
        config: n.config || {},
        inputs: n.inputs || ['input'],
        outputs: n.outputs || ['output'],
        status: 'IDLE',
      },
    }))
    const rfEdges: Edge[] = (wf.edges || []).map((e: any, idx: number) => ({
      id: e.id || `edge_${e.source}_${e.target}_${idx}`,
      source: e.source,
      target: e.target,
      sourceHandle: e.sourceHandle || undefined,
      targetHandle: e.targetHandle || undefined,
      type: 'agentflowEdge',
      data: { label: e.label || '', active: false },
    }))
    set({
      workflowId: wf.workflow_id,
      workflowName: wf.name,
      workflowDescription: wf.description || '',
      nodes: rfNodes,
      edges: rfEdges,
      selectedNodeId: null,
      saveStatus: 'SAVED',
      executionStatus: 'IDLE',
      activeExecutionId: null,
      activeEdgeIds: {},
      historyPast: [],
      historyFuture: [],
    })
  },

  setWorkflowMeta: (workflowName, workflowDescription) =>
    set((s) => ({
      workflowName,
      workflowDescription: workflowDescription ?? s.workflowDescription,
      saveStatus: 'UNSAVED',
    })),

  setSaveStatus: (saveStatus) => set({ saveStatus }),

  setNodes: (nodes) => set({ nodes, saveStatus: 'UNSAVED' }),
  setEdges: (edges) => set({ edges, saveStatus: 'UNSAVED' }),

  pushHistory: () =>
    set((s) => ({
      historyPast: [...s.historyPast.slice(-25), { nodes: structuredClone(s.nodes), edges: structuredClone(s.edges) }],
      historyFuture: [],
    })),

  undo: () => {
    const { historyPast, historyFuture, nodes, edges } = get()
    if (historyPast.length === 0) return
    const prev = historyPast[historyPast.length - 1]
    set({
      nodes: prev.nodes,
      edges: prev.edges,
      historyPast: historyPast.slice(0, -1),
      historyFuture: [{ nodes: structuredClone(nodes), edges: structuredClone(edges) }, ...historyFuture.slice(0, 25)],
      saveStatus: 'UNSAVED',
    })
  },

  redo: () => {
    const { historyPast, historyFuture, nodes, edges } = get()
    if (historyFuture.length === 0) return
    const next = historyFuture[0]
    set({
      nodes: next.nodes,
      edges: next.edges,
      historyPast: [...historyPast.slice(-25), { nodes: structuredClone(nodes), edges: structuredClone(edges) }],
      historyFuture: historyFuture.slice(1),
      saveStatus: 'UNSAVED',
    })
  },

  selectNode: (selectedNodeId) => set({ selectedNodeId }),

  updateNodeConfig: (nodeId, config, label) =>
    set((s) => ({
      saveStatus: 'UNSAVED',
      nodes: s.nodes.map((n) =>
        n.id === nodeId
          ? {
              ...n,
              data: {
                ...n.data,
                label: label !== undefined ? label : n.data.label,
                config: { ...n.data.config, ...config },
              },
            }
          : n
      ),
    })),

  setNodeRuntimeState: (nodeId, status, patch) =>
    set((s) => ({
      nodes: s.nodes.map((n) =>
        n.id === nodeId
          ? {
              ...n,
              data: {
                ...n.data,
                status,
                ...(patch || {}),
              },
            }
          : n
      ),
    })),

  resetExecutionStates: () =>
    set((s) => ({
      activeEdgeIds: {},
      pendingApproval: null,
      nodes: s.nodes.map((n) => ({
        ...n,
        data: {
          ...n.data,
          status: 'IDLE',
          lastError: undefined,
          lastOutput: undefined,
          durationMs: undefined,
          tokens: undefined,
        },
      })),
    })),

  setActiveExecution: (activeExecutionId, executionStatus) => set({ activeExecutionId, executionStatus }),

  setActiveEdge: (edgeId, active) =>
    set((s) => ({
      activeEdgeIds: { ...s.activeEdgeIds, [edgeId]: active },
    })),

  setPendingApproval: (pendingApproval) => set({ pendingApproval }),

  setArchonActivity: (archonActivity) => set({ archonActivity }),

  pushEvent: (evt) =>
    set((s) => {
      const nextEvents = [...s.events.slice(-299), evt]
      const nextNotifs = [...s.notifications]
      if (evt.event_type === 'workflow_failed' || evt.event_type === 'execution_error' || evt.event_type === 'approval_required') {
        nextNotifs.unshift({
          id: `${evt.timestamp}_${Math.random()}`,
          title: evt.event_type.toUpperCase(),
          message: evt.payload?.error || evt.payload?.prompt || evt.payload?.message || 'Runtime event',
          level: evt.event_type === 'approval_required' ? 'warning' : 'error',
          ts: evt.timestamp,
        })
      }
      return { events: nextEvents, notifications: nextNotifs.slice(0, 30) }
    }),

  setInitialEvents: (events) => set({ events }),
  clearEvents: () => set({ events: [] }),
}))
