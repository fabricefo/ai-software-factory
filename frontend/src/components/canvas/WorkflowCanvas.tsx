import React, { useCallback, useRef } from 'react'
import {
  ReactFlow,
  ReactFlowProvider,
  Background,
  Controls,
  MiniMap,
  useReactFlow,
} from '@xyflow/react'
import type { Node, NodeMouseHandler } from '@xyflow/react'
import { useFactoryStore } from '../../store/useFactoryStore'
import { nodeTypes } from './nodes'
import type { NodeType } from '../../types'

const CanvasInner: React.FC = () => {
  const reactFlowWrapper = useRef<HTMLDivElement>(null)
  const { screenToFlowPosition } = useReactFlow()

  const nodes = useFactoryStore((state) => state.nodes)
  const edges = useFactoryStore((state) => state.edges)
  const onNodesChange = useFactoryStore((state) => state.onNodesChange)
  const onEdgesChange = useFactoryStore((state) => state.onEdgesChange)
  const onConnect = useFactoryStore((state) => state.onConnect)
  const setSelectedNodeId = useFactoryStore((state) => state.setSelectedNodeId)
  const addNode = useFactoryStore((state) => state.addNode)

  const onDragOver = useCallback((event: React.DragEvent) => {
    event.preventDefault()
    event.dataTransfer.dropEffect = 'move'
  }, [])

  const onDrop = useCallback(
    (event: React.DragEvent) => {
      event.preventDefault()
      const rawData = event.dataTransfer.getData('application/reactflow')
      if (!rawData) return

      try {
        const item = JSON.parse(rawData)
        const position = screenToFlowPosition({
          x: event.clientX,
          y: event.clientY,
        })

        // Map drop type to NodeType
        let mappedType: NodeType = 'Agent'
        if (item.type === 'start') mappedType = 'Start'
        else if (item.type === 'end') mappedType = 'End'
        else if (item.type === 'condition') mappedType = 'Condition'
        else if (item.type === 'human_approval') mappedType = 'Human Approval'
        else if (item.type === 'agent') mappedType = 'Agent'

        addNode({
          type: mappedType,
          position,
          name: item.label,
          agent_id: item.agent_id,
        })
      } catch (err) {
        console.error('Failed to parse dropped element', err)
      }
    },
    [screenToFlowPosition, addNode]
  )

  const handleNodeClick: NodeMouseHandler = useCallback(
    (_, node: Node) => {
      setSelectedNodeId(node.id)
    },
    [setSelectedNodeId]
  )

  const handlePaneClick = useCallback(() => {
    setSelectedNodeId(null)
  }, [setSelectedNodeId])

  return (
    <div ref={reactFlowWrapper} className="h-full w-full">
      <ReactFlow
        nodes={nodes}
        edges={edges}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        onConnect={onConnect}
        nodeTypes={nodeTypes}
        onNodeClick={handleNodeClick}
        onPaneClick={handlePaneClick}
        onDragOver={onDragOver}
        onDrop={onDrop}
        fitView
        proOptions={{ hideAttribution: true }}
        className="bg-slate-950"
      >
        <Background gap={20} size={1} color="#334155" />
        <Controls
          className="!bg-slate-900 !border-slate-800 !fill-slate-200 !text-slate-200 [&>button]:!border-slate-800 [&>button]:hover:!bg-slate-800"
        />
        <MiniMap
          nodeStrokeWidth={3}
          zoomable
          pannable
          className="!bg-slate-900 !border-slate-800"
          nodeColor={(node) => {
            if (node.type === 'agentNode' || node.type === 'agent') return '#38bdf8'
            if (node.type === 'start') return '#34d399'
            if (node.type === 'end') return '#f87171'
            if (node.type === 'conditionNode' || node.type === 'condition') return '#a78bfa'
            if (node.type === 'approvalNode' || node.type === 'human_approval') return '#fbbf24'
            return '#64748b'
          }}
        />
      </ReactFlow>
    </div>
  )
}

export const WorkflowCanvas: React.FC = () => {
  return (
    <ReactFlowProvider>
      <CanvasInner />
    </ReactFlowProvider>
  )
}
