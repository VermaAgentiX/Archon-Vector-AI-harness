import { BaseEdge, EdgeLabelRenderer, getBezierPath, type EdgeProps } from '@xyflow/react'
import { useStudioStore } from '../../stores/studioStore'

export function AgentFlowEdge({
  id,
  sourceX,
  sourceY,
  targetX,
  targetY,
  sourcePosition,
  targetPosition,
  sourceHandleId,
  selected,
}: EdgeProps) {
  const isActive = useStudioStore((s) => Boolean(s.activeEdgeIds[id]))
  const [edgePath, labelX, labelY] = getBezierPath({
    sourceX,
    sourceY,
    sourcePosition,
    targetX,
    targetY,
    targetPosition,
  })

  const stroke = isActive ? '#00E5A8' : selected ? '#00C8FF' : 'rgba(120, 160, 190, 0.36)'

  return (
    <>
      {isActive && (
        <path
          d={edgePath}
          fill="none"
          stroke="rgba(0, 229, 168, 0.25)"
          strokeWidth={6}
          className="pointer-events-none"
        />
      )}
      <BaseEdge
        id={id}
        path={edgePath}
        style={{
          stroke,
          strokeWidth: isActive ? 2.4 : selected ? 2.2 : 1.5,
        }}
        className={isActive ? 'edge-flowing' : ''}
      />
      {/* Photon data packet traveling along edge ONLY when backend execution marks edge active */}
      {isActive && (
        <circle r="3.6" fill="#00C8FF" filter="drop-shadow(0 0 6px #00E5A8)">
          <animateMotion dur="0.9s" repeatCount="indefinite" path={edgePath} />
        </circle>
      )}
      {sourceHandleId && sourceHandleId !== 'output' && (
        <EdgeLabelRenderer>
          <div
            style={{
              transform: `translate(-50%, -50%) translate(${labelX}px,${labelY}px)`,
            }}
            className="nodrag nopan pointer-events-none absolute px-1.5 py-0.5 rounded bg-[#0B0F15]/90 border border-[rgba(120,160,190,0.22)] font-mono text-[9px] text-[#00C8FF] uppercase"
          >
            {sourceHandleId}
          </div>
        </EdgeLabelRenderer>
      )}
    </>
  )
}
