import { useEffect } from 'react'
import { useStudioStore } from '../stores/studioStore'
import { api } from '../services/api'
import type { RuntimeEvent } from '../types/studio'

export function useRuntimeWebSocket() {
  const setConnectionState = useStudioStore((s) => s.setConnectionState)
  const setNodeRuntimeState = useStudioStore((s) => s.setNodeRuntimeState)
  const setActiveExecution = useStudioStore((s) => s.setActiveExecution)
  const setActiveEdge = useStudioStore((s) => s.setActiveEdge)
  const setPendingApproval = useStudioStore((s) => s.setPendingApproval)
  const setArchonActivity = useStudioStore((s) => s.setArchonActivity)
  const setActiveNav = useStudioStore((s) => s.setActiveNav)
  const pushEvent = useStudioStore((s) => s.pushEvent)
  const setInitialEvents = useStudioStore((s) => s.setInitialEvents)

  useEffect(() => {
    let ws: WebSocket | null = null
    let closed = false
    let reconnectTimer: number | undefined

    api
      .health()
      .then(() => setConnectionState(useStudioStore.getState().wsConnected, true))
      .catch(() => setConnectionState(false, false))

    api
      .getRecentEvents()
      .then((res) => {
        if (res.events?.length) setInitialEvents(res.events)
      })
      .catch(() => {})

    const connect = () => {
      if (closed) return
      const proto = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
      const url = `${proto}//${window.location.host}/ws/events`
      ws = new WebSocket(url)

      ws.onopen = () => {
        setConnectionState(true, true)
      }

      ws.onclose = () => {
        setConnectionState(false, useStudioStore.getState().backendOnline)
        if (!closed) {
          reconnectTimer = window.setTimeout(connect, 2500)
        }
      }

      ws.onerror = () => {
        ws?.close()
      }

      ws.onmessage = (msg) => {
        try {
          const evt: RuntimeEvent = JSON.parse(msg.data)
          if (evt.event_type === 'pong') return
          pushEvent(evt)

          if (evt.event_type === 'archon_activity') {
            setArchonActivity({
              tool_name: evt.payload?.tool_name || evt.node_id,
              stage: evt.payload?.stage || 'completed',
              source: evt.payload?.source || 'mcp',
              params: evt.payload?.arguments || evt.payload?.params || {},
              result: evt.payload?.output ?? evt.payload?.result,
              duration_ms: evt.payload?.duration_ms || 0,
              error: evt.payload?.error || '',
              ts: evt.timestamp,
            })
            return
          }

          if (evt.event_type === 'ui_navigate' && evt.payload?.section) {
            setActiveNav(evt.payload.section)
            return
          }

          const state = useStudioStore.getState()
          const activeId = state.activeExecutionId
          const isCurrent =
            evt.event_type === 'workflow_started' || !activeId || evt.execution_id === activeId

          if (!isCurrent && evt.event_type !== 'mcp_connected' && evt.event_type !== 'mcp_disconnected') {
            return
          }

          switch (evt.event_type) {
            case 'workflow_started':
              if (evt.workflow_id && evt.workflow_id !== state.workflowId && !evt.workflow_id.startsWith('archon_')) {
                fetch(`/api/workflows/${evt.workflow_id}`)
                  .then((r) => (r.ok ? r.json() : null))
                  .then((wf) => {
                    if (wf?.nodes) useStudioStore.getState().loadWorkflowGraph(wf)
                  })
                  .catch(() => {})
              }
              setActiveExecution(evt.execution_id, 'RUNNING')
              break
            case 'workflow_paused':
              setActiveExecution(evt.execution_id, 'PAUSED')
              break
            case 'workflow_completed':
              setActiveExecution(evt.execution_id, 'COMPLETED')
              // Clear flowing edge animation once workflow completes
              Object.keys(useStudioStore.getState().activeEdgeIds).forEach((eid) => setActiveEdge(eid, false))
              break
            case 'workflow_failed':
              setActiveExecution(evt.execution_id, 'FAILED')
              Object.keys(useStudioStore.getState().activeEdgeIds).forEach((eid) => setActiveEdge(eid, false))
              break
            case 'workflow_cancelled':
              setActiveExecution(evt.execution_id, 'CANCELLED')
              Object.keys(useStudioStore.getState().activeEdgeIds).forEach((eid) => setActiveEdge(eid, false))
              break
            case 'node_queued':
              setNodeRuntimeState(evt.node_id, 'QUEUED')
              break
            case 'node_started': {
              setNodeRuntimeState(evt.node_id, 'RUNNING')
              // Illuminate incoming edges feeding this running node
              const edges = useStudioStore.getState().edges
              edges.filter((e) => e.target === evt.node_id).forEach((e) => setActiveEdge(e.id, true))
              break
            }
            case 'node_waiting':
              setNodeRuntimeState(evt.node_id, 'WAITING')
              break
            case 'node_retrying':
              setNodeRuntimeState(evt.node_id, 'RETRYING', { lastError: evt.payload?.error })
              break
            case 'node_completed': {
              setNodeRuntimeState(evt.node_id, 'COMPLETED', {
                lastOutput: evt.payload?.output,
                durationMs: evt.payload?.duration_ms,
                tokens: evt.payload?.tokens,
              })
              const edges = useStudioStore.getState().edges
              edges.filter((e) => e.target === evt.node_id).forEach((e) => setActiveEdge(e.id, false))
              const activeOutgoing: string[] = evt.payload?.active_edges || []
              edges
                .filter((e) => e.source === evt.node_id && (activeOutgoing.length === 0 || activeOutgoing.includes(e.id)))
                .forEach((e) => setActiveEdge(e.id, true))
              break
            }
            case 'node_failed': {
              setNodeRuntimeState(evt.node_id, 'FAILED', {
                lastError: evt.payload?.error,
                durationMs: evt.payload?.duration_ms,
              })
              const edges = useStudioStore.getState().edges
              edges.filter((e) => e.target === evt.node_id).forEach((e) => setActiveEdge(e.id, false))
              break
            }
            case 'approval_required':
              setNodeRuntimeState(evt.node_id, 'WAITING')
              setPendingApproval({
                executionId: evt.execution_id,
                nodeId: evt.node_id,
                prompt: evt.payload?.prompt || 'Approve action?',
                proposal: evt.payload?.proposal,
              })
              break
            case 'approval_resolved':
              setPendingApproval(null)
              break
          }
        } catch {
          // ignore malformed messages
        }
      }
    }

    connect()
    const pingTimer = window.setInterval(() => {
      if (ws && ws.readyState === WebSocket.OPEN) {
        ws.send('ping')
      }
    }, 15000)

    return () => {
      closed = true
      window.clearTimeout(reconnectTimer)
      window.clearInterval(pingTimer)
      ws?.close()
    }
  }, [setActiveEdge, setActiveExecution, setActiveNav, setConnectionState, setInitialEvents, setArchonActivity, setNodeRuntimeState, setPendingApproval, pushEvent])
}
