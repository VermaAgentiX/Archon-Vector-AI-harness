import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import {
  addEdge,
  Background,
  BackgroundVariant,
  Controls,
  MiniMap,
  Panel,
  ReactFlow,
  useReactFlow,
  type Connection,
  type Edge,
  type Node,
  type OnEdgesChange,
  type OnNodesChange,
} from '@xyflow/react'
import { useQuery } from '@tanstack/react-query'
import {
  CheckCircle2,
  ChevronDown,
  ChevronRight,
  Copy,
  Expand,
  LayoutGrid,
  Maximize2,
  Minimize2,
  Play,
  Search,
  ShieldAlert,
  Trash2,
  XCircle,
} from 'lucide-react'
import { AgentFlowNode } from '../nodes/AgentFlowNode'
import { AgentFlowEdge } from '../edges/AgentFlowEdge'
import { useStudioStore } from '../../stores/studioStore'
import { api } from '../../services/api'
import type { NodeCatalogItem, StudioNodeData } from '../../types/studio'

const CATEGORIES = [
  { id: 'ai_llm', label: 'AI / LLM', color: '#00C8FF' },
  { id: 'agent', label: 'Agents', color: '#00E5A8' },
  { id: 'mcp', label: 'FastMCP', color: '#A78BFA' },
  { id: 'memory', label: 'Memory', color: '#38BDF8' },
  { id: 'logic', label: 'Logic & Flow', color: '#FFB547' },
  { id: 'python', label: 'Python & HTTP', color: '#34D399' },
  { id: 'io', label: 'Input / Output', color: '#94A3B8' },
]

function CanvasInner({ onRun }: { onRun?: () => void }) {
  const nodes = useStudioStore((s) => s.nodes)
  const edges = useStudioStore((s) => s.edges)
  const setNodes = useStudioStore((s) => s.setNodes)
  const setEdges = useStudioStore((s) => s.setEdges)
  const pushHistory = useStudioStore((s) => s.pushHistory)
  const selectNode = useStudioStore((s) => s.selectNode)
  const setInspectorOpen = useStudioStore((s) => s.setInspectorOpen)
  const canvasMaximized = useStudioStore((s) => s.canvasMaximized)
  const setCanvasMaximized = useStudioStore((s) => s.setCanvasMaximized)
  const executionStatus = useStudioStore((s) => s.executionStatus)
  const pendingApproval = useStudioStore((s) => s.pendingApproval)
  const setPendingApproval = useStudioStore((s) => s.setPendingApproval)

  const { screenToFlowPosition, fitView } = useReactFlow()
  const workflowId = useStudioStore((s) => s.workflowId)
  const wrapperRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const t = window.setTimeout(() => fitView({ padding: 0.18, duration: 250 }), 60)
    return () => window.clearTimeout(t)
  }, [workflowId, canvasMaximized, fitView])

  const [paletteOpen, setPaletteOpen] = useState(true)
  const [preMaxPalette, setPreMaxPalette] = useState(true)

  const handleToggleMaximize = () => {
    if (!canvasMaximized) {
      setPreMaxPalette(paletteOpen)
      setPaletteOpen(false)
      setCanvasMaximized(true)
      if (!document.fullscreenElement) {
        document.documentElement.requestFullscreen?.().catch(() => {})
      }
    } else {
      setPaletteOpen(preMaxPalette)
      setCanvasMaximized(false)
      if (document.fullscreenElement) {
        document.exitFullscreen?.().catch(() => {})
      }
    }
  }
  const [search, setSearch] = useState('')
  const [openCats, setOpenCats] = useState<Record<string, boolean>>({
    ai_llm: true,
    agent: true,
    mcp: true,
    memory: false,
    logic: true,
    python: false,
    io: false,
  })
  const [contextMenu, setContextMenu] = useState<{ x: number; y: number; nodeId: string } | null>(null)

  const { data: catalogData } = useQuery({
    queryKey: ['node-catalog'],
    queryFn: api.getNodeCatalog,
  })
  const catalog: NodeCatalogItem[] = catalogData?.nodes || []

  const nodeTypes = useMemo(() => ({ agentflowNode: AgentFlowNode }), [])
  const edgeTypes = useMemo(() => ({ agentflowEdge: AgentFlowEdge }), [])

  const onNodesChange: OnNodesChange<Node<StudioNodeData>> = useCallback(
    (changes) => {
      const prevStatus = useStudioStore.getState().saveStatus
      setNodes(changes.applyTo(useStudioStore.getState().nodes))
      const isStructural = changes.toArray().some((c) => c.type !== 'dimensions' && c.type !== 'select')
      if (!isStructural && prevStatus === 'SAVED') {
        useStudioStore.getState().setSaveStatus('SAVED')
      }
    },
    [setNodes]
  )

  const onEdgesChange: OnEdgesChange<Edge> = useCallback(
    (changes) => {
      const prevStatus = useStudioStore.getState().saveStatus
      setEdges(changes.applyTo(useStudioStore.getState().edges))
      const isStructural = changes.toArray().some((c) => c.type !== 'select')
      if (!isStructural && prevStatus === 'SAVED') {
        useStudioStore.getState().setSaveStatus('SAVED')
      }
    },
    [setEdges]
  )

  const onConnect = useCallback(
    (params: Connection) => {
      pushHistory()
      const newEdge: Edge = {
        ...params,
        id: `edge_${params.source}_${params.target}_${Date.now()}`,
        type: 'agentflowEdge',
      } as Edge
      setEdges(addEdge(newEdge, useStudioStore.getState().edges))
    },
    [pushHistory, setEdges]
  )

  const spawnNode = useCallback(
    (item: NodeCatalogItem, position: { x: number; y: number }) => {
      pushHistory()
      const id = `${item.type}_${Date.now().toString(36).slice(-4)}`
      const newNode: Node<StudioNodeData> = {
        id,
        type: 'agentflowNode',
        position,
        data: {
          label: item.label,
          nodeType: item.type,
          category: item.category,
          description: item.description,
          config: structuredClone(item.defaultConfig || {}),
          inputs: item.inputs || ['input'],
          outputs: item.outputs || ['output'],
          status: 'IDLE',
        },
      }
      setNodes([...useStudioStore.getState().nodes, newNode])
      selectNode(id)
      setInspectorOpen(true)
    },
    [pushHistory, selectNode, setInspectorOpen, setNodes]
  )

  const onDrop = useCallback(
    (event: React.DragEvent) => {
      event.preventDefault()
      const raw = event.dataTransfer.getData('application/agentflow-node')
      if (!raw) return
      const item: NodeCatalogItem = JSON.parse(raw)
      const position = screenToFlowPosition({ x: event.clientX, y: event.clientY })
      spawnNode(item, position)
    },
    [screenToFlowPosition, spawnNode]
  )

  const handleAutoLayout = () => {
    pushHistory()
    const currentNodes = useStudioStore.getState().nodes
    const currentEdges = useStudioStore.getState().edges
    const depth: Record<string, number> = {}
    currentNodes.forEach((n) => (depth[n.id] = 0))
    for (let i = 0; i < currentNodes.length; i++) {
      currentEdges.forEach((e) => {
        if ((depth[e.source] ?? 0) + 1 > (depth[e.target] ?? 0)) {
          depth[e.target] = (depth[e.source] ?? 0) + 1
        }
      })
    }
    const cols: Record<number, Node<StudioNodeData>[]> = {}
    currentNodes.forEach((n) => {
      const d = depth[n.id] || 0
      cols[d] = cols[d] || []
      cols[d].push(n)
    })
    const laidOut = currentNodes.map((n) => {
      const d = depth[n.id] || 0
      const idx = cols[d].findIndex((x) => x.id === n.id)
      return {
        ...n,
        position: { x: 80 + d * 305, y: 90 + idx * 175 },
      }
    })
    setNodes(laidOut)
    window.setTimeout(() => fitView({ padding: 0.2, duration: 300 }), 40)
  }

  const duplicateNode = (nodeId: string) => {
    const src = nodes.find((n) => n.id === nodeId)
    if (!src) return
    pushHistory()
    const copyId = `${src.data.nodeType}_${Date.now().toString(36).slice(-4)}`
    const copy: Node<StudioNodeData> = {
      ...structuredClone(src),
      id: copyId,
      position: { x: src.position.x + 40, y: src.position.y + 40 },
      selected: false,
      data: { ...structuredClone(src.data), label: `${src.data.label} (Copy)`, status: 'IDLE' },
    }
    setNodes([...nodes, copy])
    setContextMenu(null)
  }

  const deleteNode = (nodeId: string) => {
    pushHistory()
    setNodes(nodes.filter((n) => n.id !== nodeId))
    setEdges(edges.filter((e) => e.source !== nodeId && e.target !== nodeId))
    selectNode(null)
    setContextMenu(null)
  }

  const filteredCatalog = catalog.filter(
    (item) =>
      !search.trim() ||
      item.label.toLowerCase().includes(search.toLowerCase()) ||
      item.type.toLowerCase().includes(search.toLowerCase()) ||
      item.description.toLowerCase().includes(search.toLowerCase())
  )

  return (
    <div className="flex-1 h-full flex overflow-hidden relative bg-[#07090D]">
      {/* Node Library Drawer (Left of Canvas, inspired by Image #3) */}
      <div
        className={`h-full bg-[#0B0F15]/95 border-r border-[rgba(120,160,190,0.18)] flex flex-col transition-all duration-200 shrink-0 ${
          paletteOpen ? 'w-[228px]' : 'w-0 overflow-hidden border-r-0'
        }`}
      >
        <div className="p-2.5 border-b border-[rgba(120,160,190,0.14)] space-y-2">
          <div className="flex items-center justify-between">
            <span className="font-mono text-[10px] tracking-[0.15em] text-[#E8F0F7] uppercase">Node Library</span>
            <span className="font-mono text-[9px] text-[#00E5A8]">{catalog.length} NODES</span>
          </div>
          <div className="relative">
            <Search className="w-3.5 h-3.5 text-[#8291A5] absolute left-2 top-2" />
            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search nodes..."
              className="w-full bg-[#07090D] border border-[rgba(120,160,190,0.2)] focus:border-[#00E5A8]/60 rounded pl-7 pr-2 py-1 text-[11px] text-[#E8F0F7] outline-none"
            />
          </div>
        </div>

        <div className="flex-1 overflow-y-auto p-2 space-y-2">
          {CATEGORIES.map((cat) => {
            const items = filteredCatalog.filter((c) => c.category === cat.id)
            if (items.length === 0) return null
            const isOpen = search.trim() ? true : openCats[cat.id]
            return (
              <div key={cat.id} className="space-y-1">
                <button
                  onClick={() => setOpenCats((s) => ({ ...s, [cat.id]: !s[cat.id] }))}
                  className="w-full flex items-center justify-between px-1.5 py-1 rounded hover:bg-[#151C26] text-[11px] font-medium text-[#E8F0F7] cursor-pointer"
                >
                  <span className="flex items-center gap-1.5">
                    <span className="w-1.5 h-1.5 rounded-full" style={{ background: cat.color }} />
                    <span>{cat.label}</span>
                  </span>
                  <span className="flex items-center gap-1 text-[#8291A5] font-mono text-[9px]">
                    {items.length}
                    {isOpen ? <ChevronDown className="w-3 h-3" /> : <ChevronRight className="w-3 h-3" />}
                  </span>
                </button>
                {isOpen && (
                  <div className="space-y-1 pl-1">
                    {items.map((item) => (
                      <div
                        key={item.type}
                        draggable
                        onDragStart={(e) => {
                          e.dataTransfer.setData('application/agentflow-node', JSON.stringify(item))
                          e.dataTransfer.effectAllowed = 'move'
                        }}
                        onClick={() => spawnNode(item, { x: 240 + (nodes.length % 4) * 50, y: 140 + (nodes.length % 5) * 45 })}
                        title={`${item.description} (Drag or Click to add)`}
                        className="px-2 py-1.5 rounded bg-[#10151D] hover:bg-[#151C26] border border-[rgba(120,160,190,0.14)] hover:border-[#00E5A8]/45 cursor-grab active:cursor-grabbing transition-all"
                      >
                        <div className="text-[11px] font-medium text-[#E8F0F7] truncate">{item.label}</div>
                        <div className="font-mono text-[9px] text-[#8291A5] truncate">{item.type}</div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )
          })}
        </div>
      </div>

      {/* Main React Flow Canvas */}
      <div
        ref={wrapperRef}
        className="flex-1 h-full relative"
        onDragOver={(e) => {
          e.preventDefault()
          e.dataTransfer.dropEffect = 'move'
        }}
        onDrop={onDrop}
        onClick={() => setContextMenu(null)}
      >
        <ReactFlow
          nodes={nodes}
          edges={edges}
          onNodesChange={onNodesChange}
          onEdgesChange={onEdgesChange}
          onConnect={onConnect}
          nodeTypes={nodeTypes}
          edgeTypes={edgeTypes}
          onNodeClick={(_e, node) => {
            selectNode(node.id)
            setInspectorOpen(true)
            setContextMenu(null)
          }}
          onPaneClick={() => {
            selectNode(null)
            setContextMenu(null)
          }}
          onNodeContextMenu={(e, node) => {
            e.preventDefault()
            setContextMenu({ x: e.clientX, y: e.clientY, nodeId: node.id })
          }}
          fitView
          minZoom={0.25}
          maxZoom={2}
          className="dark bg-[radial-gradient(circle_at_center,rgba(120,160,190,0.05)_0%,#07090D_82%)]"
          deleteKeyCode={['Delete', 'Backspace']}
          multiSelectionKeyCode={['Shift', 'Control']}
        >
          <Background id="grid-minor" variant={BackgroundVariant.Lines} gap={24} lineWidth={1} color="rgba(160, 185, 205, 0.06)" />
          <Background id="grid-major" variant={BackgroundVariant.Lines} gap={120} lineWidth={1} color="rgba(160, 185, 205, 0.14)" />
          <Controls position="bottom-left" />
          <MiniMap
            position="bottom-right"
            nodeColor={(n) => {
              const st = (n.data as any)?.status
              if (st === 'COMPLETED') return '#00E5A8'
              if (st === 'RUNNING') return '#00C8FF'
              if (st === 'FAILED') return '#FF4D67'
              return '#2A394D'
            }}
            maskColor="rgba(7, 9, 13, 0.72)"
          />

          {/* Top Canvas Floating Toolbar */}
          <Panel position="top-left" className="flex items-center gap-1.5">
            <button
              onClick={() => setPaletteOpen((v) => !v)}
              className="px-2.5 py-1 rounded tech-panel font-mono text-[10px] text-[#E8F0F7] hover:text-[#00E5A8] cursor-pointer"
            >
              {paletteOpen ? 'HIDE LIBRARY' : 'NODE LIBRARY'}
            </button>
            <button
              onClick={handleAutoLayout}
              className="flex items-center gap-1 px-2.5 py-1 rounded tech-panel font-mono text-[10px] text-[#E8F0F7] hover:text-[#00C8FF] cursor-pointer"
            >
              <LayoutGrid className="w-3 h-3" /> AUTO LAYOUT
            </button>
            <button
              onClick={() => fitView({ padding: 0.2, duration: 300 })}
              className="flex items-center gap-1 px-2.5 py-1 rounded tech-panel font-mono text-[10px] text-[#E8F0F7] hover:text-[#00C8FF] cursor-pointer"
            >
              <Maximize2 className="w-3 h-3" /> FIT
            </button>
            <button
              onClick={handleToggleMaximize}
              title={canvasMaximized ? 'Restore Flow Designer (Esc)' : 'Maximize Flow Designer to Full Screen'}
              className={`flex items-center gap-1 px-2.5 py-1 rounded font-mono text-[10px] cursor-pointer transition-colors ${
                canvasMaximized
                  ? 'bg-[#00E5A8] text-[#07090D] font-semibold'
                  : 'tech-panel text-[#00E5A8] hover:border-[#00E5A8]/60'
              }`}
            >
              {canvasMaximized ? <Minimize2 className="w-3 h-3" /> : <Expand className="w-3 h-3" />}
              <span>{canvasMaximized ? 'RESTORE' : 'MAXIMIZE'}</span>
            </button>
            {canvasMaximized && onRun && (
              <button
                onClick={onRun}
                disabled={executionStatus === 'RUNNING'}
                className="flex items-center gap-1 px-2.5 py-1 rounded bg-[#00C8FF] text-[#07090D] font-mono text-[10px] font-semibold cursor-pointer disabled:opacity-50"
              >
                <Play className="w-3 h-3 fill-current" />
                <span>{executionStatus === 'RUNNING' ? 'RUNNING' : 'RUN'}</span>
              </button>
            )}
          </Panel>

          {/* Top-right Canvas telemetry badge */}
          <Panel position="top-right" className="tech-panel rounded px-2.5 py-1 font-mono text-[10px] text-[#8291A5] flex items-center gap-3">
            <span>NODES: <strong className="text-[#E8F0F7]">{nodes.length}</strong></span>
            <span>LINKS: <strong className="text-[#00C8FF]">{edges.length}</strong></span>
          </Panel>
        </ReactFlow>

        {/* Node Context Menu */}
        {contextMenu && (
          <div
            style={{ top: contextMenu.y - 48, left: contextMenu.x - (paletteOpen ? 228 : 0) }}
            className="fixed z-50 w-44 tech-panel rounded-md py-1 shadow-2xl"
          >
            <button
              onClick={() => duplicateNode(contextMenu.nodeId)}
              className="w-full px-3 py-1.5 text-left text-[11px] text-[#E8F0F7] hover:bg-[#151C26] flex items-center gap-2 cursor-pointer"
            >
              <Copy className="w-3.5 h-3.5 text-[#00C8FF]" /> Duplicate Node
            </button>
            <button
              onClick={() => deleteNode(contextMenu.nodeId)}
              className="w-full px-3 py-1.5 text-left text-[11px] text-[#FF4D67] hover:bg-[#151C26] flex items-center gap-2 cursor-pointer"
            >
              <Trash2 className="w-3.5 h-3.5" /> Delete Node
            </button>
          </div>
        )}

        {/* Human-in-the-Loop Approval Gate Modal */}
        {pendingApproval && (
          <div className="absolute inset-0 z-50 bg-[#07090D]/80 backdrop-blur-sm flex items-center justify-center p-4">
            <div className="w-full max-w-lg tech-panel rounded-lg p-5 border border-[#FFB547]/50 shadow-[0_0_40px_rgba(255,181,71,0.2)] space-y-4">
              <div className="flex items-center gap-2.5 text-[#FFB547]">
                <ShieldAlert className="w-5 h-5" />
                <div className="font-mono text-[12px] font-semibold tracking-wider uppercase">
                  Human Approval Required // Node @{pendingApproval.nodeId}
                </div>
              </div>
              <p className="text-[13px] text-[#E8F0F7]">{pendingApproval.prompt}</p>
              <pre className="bg-[#07090D] border border-[rgba(120,160,190,0.18)] rounded p-3 font-mono text-[11px] text-[#00C8FF] max-h-44 overflow-auto">
                {JSON.stringify(pendingApproval.proposal, null, 2)}
              </pre>
              <div className="flex items-center justify-end gap-2">
                <button
                  onClick={async () => {
                    await api.approveNode(pendingApproval.executionId, pendingApproval.nodeId, false, 'Rejected by operator')
                    setPendingApproval(null)
                  }}
                  className="flex items-center gap-1.5 px-3 py-1.5 rounded bg-[#FF4D67]/15 border border-[#FF4D67]/40 text-[#FF4D67] font-mono text-[11px] cursor-pointer hover:bg-[#FF4D67]/25"
                >
                  <XCircle className="w-3.5 h-3.5" /> REJECT
                </button>
                <button
                  onClick={async () => {
                    await api.approveNode(pendingApproval.executionId, pendingApproval.nodeId, true, 'Approved by operator')
                    setPendingApproval(null)
                  }}
                  className="flex items-center gap-1.5 px-4 py-1.5 rounded bg-[#00E5A8] text-[#07090D] font-mono text-[11px] font-semibold cursor-pointer hover:bg-[#00E5A8]/90"
                >
                  <CheckCircle2 className="w-3.5 h-3.5" /> APPROVE & CONTINUE
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export function WorkflowCanvas({ onRun }: { onRun?: () => void }) {
  return <CanvasInner onRun={onRun} />
}
