import { create } from 'zustand'
import type {
  Node,
  Edge,
  Connection,
  OnNodesChange,
  OnEdgesChange,
} from '@xyflow/react'
import {
  addEdge,
  MarkerType,
} from '@xyflow/react'
import {
  applyNodeChanges,
  applyEdgeChanges,
} from '@xyflow/system'
import type {
  WorkflowDefinition,
  NodeDefinition,
  EdgeDefinition,
  AgentDefinition,
  SkillDefinition,
  RunState,
  NodeType,
  NodeExecutionStatus,
  Position,
  ArtifactMetadata,
  Artifact,
  MCPServerConfig,
  MCPServerInfo,
  MCPToolDefinition,
  MCPToolCallRequest,
  MCPToolCallResult,
} from '../types'
import { api } from '../services/api'

export type ViewMode = 'studio' | 'agents' | 'skills' | 'runs' | 'mcp'

interface FactoryState {
  // Navigation
  activeView: ViewMode
  setActiveView: (view: ViewMode) => void

  // Workflows & Canvas
  workflows: WorkflowDefinition[]
  activeWorkflow: WorkflowDefinition | null
  nodes: Node[]
  edges: Edge[]
  selectedNodeId: string | null
  isSaving: boolean
  isLoading: boolean

  // Node selection & changes
  setSelectedNodeId: (id: string | null) => void
  onNodesChange: OnNodesChange<Node>
  onEdgesChange: OnEdgesChange<Edge>
  onConnect: (connection: Connection) => void

  // Canvas Actions
  addNode: (nodeData: { type: NodeType; position: Position; name?: string; agent_id?: string }) => void
  updateNodeData: (nodeId: string, updates: Partial<NodeDefinition> & Record<string, any>) => void
  removeNode: (nodeId: string) => void

  // Workflow CRUD
  loadWorkflows: () => Promise<void>
  selectWorkflow: (id: string) => Promise<void>
  createNewWorkflow: () => void
  updateWorkflowMeta: (updates: Partial<WorkflowDefinition>) => void
  saveWorkflow: () => Promise<void>
  deleteWorkflow: (id: string) => Promise<void>

  // Catalogs
  agents: AgentDefinition[]
  skills: SkillDefinition[]
  loadCatalogs: () => Promise<void>

  // Execution & Live Runs
  runs: RunState[]
  activeRun: RunState | null
  nodeStatuses: Record<string, NodeExecutionStatus>
  runLogs: Array<{ id: string; timestamp: string; event: string; data?: any }>
  artifactsByRun: Record<string, ArtifactMetadata[]>
  selectedArtifact: Artifact | null
  isLoadingArtifact: boolean

  loadRuns: () => Promise<void>
  startCurrentRun: (inputs?: Record<string, any>) => Promise<void>
  cancelCurrentRun: () => Promise<void>
  approveCurrentRun: (decision: 'approved' | 'rejected', feedback?: string) => Promise<void>
  subscribeToRunStream: (runId: string) => void
  loadRunArtifacts: (runId: string) => Promise<ArtifactMetadata[]>
  selectArtifact: (runId: string, artifactId: string) => Promise<void>
  clearSelectedArtifact: () => void

  // Model Context Protocol (MCP)
  mcpServers: MCPServerInfo[]
  mcpTools: MCPToolDefinition[]
  isLoadingMcp: boolean
  loadMcpServers: () => Promise<void>
  registerMcpServer: (config: MCPServerConfig) => Promise<void>
  deleteMcpServer: (serverId: string) => Promise<void>
  discoverMcpTools: (serverId: string) => Promise<void>
  loadMcpTools: (serverId?: string) => Promise<void>
  callMcpTool: (request: MCPToolCallRequest) => Promise<MCPToolCallResult>
}

let eventSourceInstance: EventSource | null = null

export const useFactoryStore = create<FactoryState>((set, get) => ({
  activeView: 'studio',
  setActiveView: (view) => set({ activeView: view }),

  workflows: [],
  activeWorkflow: null,
  nodes: [],
  edges: [],
  selectedNodeId: null,
  isSaving: false,
  isLoading: false,

  agents: [],
  skills: [],

  mcpServers: [],
  mcpTools: [],
  isLoadingMcp: false,

  runs: [],
  activeRun: null,
  nodeStatuses: {},
  runLogs: [],
  artifactsByRun: {},
  selectedArtifact: null,
  isLoadingArtifact: false,

  setSelectedNodeId: (id) => set({ selectedNodeId: id }),

  onNodesChange: (changes) => {
    set({
      nodes: applyNodeChanges(get().nodes, changes),
    })
  },

  onEdgesChange: (changes) => {
    set({
      edges: applyEdgeChanges(get().edges, changes),
    })
  },

  onConnect: (connection) => {
    set({
      edges: addEdge(
        {
          ...connection,
          type: 'smoothstep',
          animated: true,
          markerEnd: { type: MarkerType.ArrowClosed, color: '#38bdf8' },
          style: { stroke: '#38bdf8', strokeWidth: 2 },
        },
        get().edges
      ),
    })
  },

  addNode: ({ type, position, name, agent_id }) => {
    const id = `node-${Date.now().toString(36)}`
    let nodeLabel = name || type
    if (type === 'Agent' && agent_id) {
      const agent = get().agents.find((a) => a.id === agent_id)
      if (agent) nodeLabel = agent.name
    }

    const newNodeDefinition: NodeDefinition = {
      id,
      name: nodeLabel,
      type,
      position,
      agent_id: agent_id || (type === 'Agent' ? get().agents[0]?.id : undefined),
      human_approval_message: type === 'Human Approval' ? 'Validation humaine requise' : undefined,
      condition_expr: type === 'Condition' ? 'state.has_errors == false' : undefined,
    }

    const reactFlowNode: Node = {
      id,
      type: type === 'Agent' ? 'agentNode' : type === 'Human Approval' ? 'approvalNode' : type === 'Condition' ? 'conditionNode' : 'controlNode',
      position,
      data: {
        ...newNodeDefinition,
        label: nodeLabel,
      },
    }

    set({
      nodes: [...get().nodes, reactFlowNode],
      selectedNodeId: id,
    })
  },

  updateNodeData: (nodeId, updates) => {
    set({
      nodes: get().nodes.map((node) => {
        if (node.id === nodeId) {
          const updatedData = { ...node.data, ...updates }
          return {
            ...node,
            data: updatedData,
          }
        }
        return node
      }),
    })
  },

  removeNode: (nodeId) => {
    set({
      nodes: get().nodes.filter((n) => n.id !== nodeId),
      edges: get().edges.filter((e) => e.source !== nodeId && e.target !== nodeId),
      selectedNodeId: get().selectedNodeId === nodeId ? null : get().selectedNodeId,
    })
  },

  loadWorkflows: async () => {
    set({ isLoading: true })
    try {
      const workflows = await api.listWorkflows()
      set({ workflows })
      if (!get().activeWorkflow && workflows.length > 0) {
        await get().selectWorkflow(workflows[0].id)
      }
    } catch (err) {
      console.error('Failed to load workflows', err)
    } finally {
      set({ isLoading: false })
    }
  },

  selectWorkflow: async (id: string) => {
    try {
      const wf = await api.getWorkflow(id)
      // Map workflow nodes to React Flow nodes
      const rfNodes: Node[] = wf.nodes.map((n) => {
        let nodeType = 'controlNode'
        if (n.type === 'Agent') nodeType = 'agentNode'
        else if (n.type === 'Human Approval') nodeType = 'approvalNode'
        else if (n.type === 'Condition') nodeType = 'conditionNode'

        return {
          id: n.id,
          type: nodeType,
          position: n.position || { x: 100, y: 100 },
          data: {
            ...n,
            label: n.name,
          },
        }
      })

      // Map workflow edges to React Flow edges
      const rfEdges: Edge[] = wf.edges.map((e) => ({
        id: e.id,
        source: e.source,
        target: e.target,
        label: e.label || (e.condition_value ? `Condition: ${e.condition_value}` : undefined),
        type: 'smoothstep',
        animated: true,
        markerEnd: { type: MarkerType.ArrowClosed, color: '#38bdf8' },
        style: { stroke: '#38bdf8', strokeWidth: 2 },
      }))

      set({
        activeWorkflow: wf,
        nodes: rfNodes,
        edges: rfEdges,
        selectedNodeId: null,
      })
    } catch (err) {
      console.error('Error selecting workflow:', err)
    }
  },

  createNewWorkflow: () => {
    const newWf: WorkflowDefinition = {
      id: `wf-${Date.now().toString(36)}`,
      name: 'Nouveau Workflow',
      description: 'Workflow personnalisé',
      version: '1.0.0',
      nodes: [
        {
          id: 'node-start',
          name: 'Début',
          type: 'Start',
          position: { x: 100, y: 200 },
        },
        {
          id: 'node-end',
          name: 'Fin',
          type: 'End',
          position: { x: 600, y: 200 },
        },
      ],
      edges: [
        {
          id: 'e-start-end',
          source: 'node-start',
          target: 'node-end',
        },
      ],
    }

    set({
      activeWorkflow: newWf,
      workflows: [...get().workflows, newWf],
      nodes: [
        {
          id: 'node-start',
          type: 'controlNode',
          position: { x: 100, y: 200 },
          data: { id: 'node-start', name: 'Début', type: 'Start' },
        },
        {
          id: 'node-end',
          type: 'controlNode',
          position: { x: 600, y: 200 },
          data: { id: 'node-end', name: 'Fin', type: 'End' },
        },
      ],
      edges: [
        {
          id: 'e-start-end',
          source: 'node-start',
          target: 'node-end',
          type: 'smoothstep',
          animated: true,
          markerEnd: { type: MarkerType.ArrowClosed, color: '#38bdf8' },
          style: { stroke: '#38bdf8', strokeWidth: 2 },
        },
      ],
      selectedNodeId: null,
    })
  },

  updateWorkflowMeta: (updates: Partial<WorkflowDefinition>) => {
    const current = get().activeWorkflow
    if (!current) return
    const updated = { ...current, ...updates }
    set({
      activeWorkflow: updated,
      workflows: get().workflows.map((w) => (w.id === updated.id ? updated : w)),
    })
  },

  saveWorkflow: async () => {
    const currentWf = get().activeWorkflow
    if (!currentWf) return

    set({ isSaving: true })
    try {
      const nodesDef: NodeDefinition[] = get().nodes.map((n) => ({
        id: n.id,
        name: (n.data?.name as string) || (n.data?.label as string) || n.id,
        type: (n.data?.type as NodeType) || 'Agent',
        position: n.position,
        agent_id: n.data?.agent_id as string | undefined,
        tool_name: n.data?.tool_name as string | undefined,
        condition_expr: n.data?.condition_expr as string | undefined,
        human_approval_message: n.data?.human_approval_message as string | undefined,
        subgraph_id: n.data?.subgraph_id as string | undefined,
        config: n.data?.config as Record<string, any> | undefined,
      }))

      const edgesDef: EdgeDefinition[] = get().edges.map((e) => ({
        id: e.id,
        source: e.source,
        target: e.target,
        label: typeof e.label === 'string' ? e.label : undefined,
      }))

      const payload: WorkflowDefinition = {
        ...currentWf,
        nodes: nodesDef,
        edges: edgesDef,
        updated_at: new Date().toISOString(),
      }

      const saved = await api.saveWorkflow(payload)
      set({
        activeWorkflow: saved,
        workflows: get().workflows.map((w) => (w.id === saved.id ? saved : w)),
      })
    } catch (err) {
      console.error('Failed to save workflow:', err)
    } finally {
      set({ isSaving: false })
    }
  },

  deleteWorkflow: async (id: string) => {
    try {
      await api.deleteWorkflow(id)
      const remaining = get().workflows.filter((w) => w.id !== id)
      set({ workflows: remaining })
      if (get().activeWorkflow?.id === id) {
        if (remaining.length > 0) {
          await get().selectWorkflow(remaining[0].id)
        } else {
          get().createNewWorkflow()
        }
      }
    } catch (err) {
      console.error('Failed to delete workflow:', err)
    }
  },

  loadCatalogs: async () => {
    try {
      const [agents, skills] = await Promise.all([api.listAgents(), api.listSkills()])
      set({ agents, skills })
    } catch (err) {
      console.error('Failed to load catalogs:', err)
    }
  },

  loadRuns: async () => {
    try {
      const runs = await api.listRuns()
      set({ runs })
    } catch (err) {
      console.error('Failed to load runs:', err)
    }
  },

  startCurrentRun: async (inputs?: Record<string, any>) => {
    const wf = get().activeWorkflow
    if (!wf) return

    try {
      // First ensure workflow is saved
      await get().saveWorkflow()
      const newRun = await api.createRun(
        wf.id,
        inputs || {
          spec_topic: 'Feature Architecture Design',
          timestamp: new Date().toISOString(),
        }
      )

      set({
        activeRun: newRun,
        nodeStatuses: {},
        runLogs: [
          {
            id: `log-${Date.now()}`,
            timestamp: new Date().toLocaleTimeString(),
            event: 'run_created',
            data: { run_id: newRun.run_id },
          },
        ],
      })

      // Start SSE telemetry listener
      get().subscribeToRunStream(newRun.run_id)

      // Trigger start
      await api.startRun(newRun.run_id)
    } catch (err) {
      console.error('Failed to start run:', err)
    }
  },

  cancelCurrentRun: async () => {
    const active = get().activeRun
    if (!active) return

    try {
      const updated = await api.cancelRun(active.run_id)
      set({ activeRun: updated })
    } catch (err) {
      console.error('Failed to cancel run:', err)
    }
  },

  approveCurrentRun: async (decision, feedback) => {
    const active = get().activeRun
    if (!active) return

    try {
      const updated = await api.approveRun(active.run_id, decision, feedback)
      set({ activeRun: updated })
    } catch (err) {
      console.error('Failed to approve run:', err)
    }
  },

  subscribeToRunStream: (runId: string) => {
    if (eventSourceInstance) {
      eventSourceInstance.close()
    }

    const es = new EventSource(`/api/runs/${encodeURIComponent(runId)}/stream`)
    eventSourceInstance = es

    es.onmessage = (msg) => {
      try {
        const payload = JSON.parse(msg.data)
        const eventName = payload.event
        const eventData = payload.data

        const logEntry = {
          id: `log-${Date.now()}-${Math.random().toString(36).substring(2, 5)}`,
          timestamp: new Date().toLocaleTimeString(),
          event: eventName,
          data: eventData,
        }

        set((state) => {
          const newLogs = [...state.runLogs, logEntry]
          const newStatuses = { ...state.nodeStatuses }

          if (eventName === 'node_started' && eventData?.node_id) {
            newStatuses[eventData.node_id] = 'running'
          } else if (eventName === 'node_completed' && eventData?.node_id) {
            newStatuses[eventData.node_id] = 'success'
          } else if (eventName === 'approval_required' && eventData?.node_id) {
            newStatuses[eventData.node_id] = 'waiting_approval'
          }

          if (eventName === 'node_completed' || eventName === 'run_completed') {
            get().loadRunArtifacts(runId).catch(() => {})
          }

          let updatedRun = state.activeRun
          if (eventName === 'run_completed') {
            if (updatedRun) updatedRun = { ...updatedRun, status: 'completed' }
            es.close()
          } else if (eventName === 'run_failed') {
            if (updatedRun) updatedRun = { ...updatedRun, status: 'failed', error: eventData?.error }
            es.close()
          } else if (eventName === 'run_cancelled') {
            if (updatedRun) updatedRun = { ...updatedRun, status: 'cancelled' }
            es.close()
          } else if (eventName === 'approval_required' && updatedRun) {
            updatedRun = {
              ...updatedRun,
              status: 'waiting_approval',
              pending_approval: {
                node_id: eventData.node_id,
                prompt_message: eventData.message || 'Validation requise',
                context: eventData.context || {},
              },
            }
          }

          return {
            runLogs: newLogs,
            nodeStatuses: newStatuses,
            activeRun: updatedRun,
          }
        })
      } catch (err) {
        console.error('Error parsing SSE event:', err)
      }
    }

    es.onerror = () => {
      es.close()
    }
  },

  loadRunArtifacts: async (runId: string) => {
    try {
      const artifacts = await api.listArtifacts(runId)
      set((state) => ({
        artifactsByRun: {
          ...state.artifactsByRun,
          [runId]: artifacts,
        },
      }))
      return artifacts
    } catch (err) {
      console.error(`Failed to load artifacts for run ${runId}:`, err)
      return []
    }
  },

  selectArtifact: async (runId: string, artifactId: string) => {
    set({ isLoadingArtifact: true })
    try {
      const artifact = await api.getArtifact(runId, artifactId)
      set({ selectedArtifact: artifact, isLoadingArtifact: false })
    } catch (err) {
      console.error(`Failed to load artifact ${artifactId}:`, err)
      set({ selectedArtifact: null, isLoadingArtifact: false })
    }
  },

  clearSelectedArtifact: () => {
    set({ selectedArtifact: null })
  },

  // Model Context Protocol (MCP) actions
  loadMcpServers: async () => {
    set({ isLoadingMcp: true })
    try {
      const servers = await api.listMCPServers()
      set({ mcpServers: servers, isLoadingMcp: false })
    } catch (err) {
      console.error('Failed to load MCP servers:', err)
      set({ isLoadingMcp: false })
    }
  },

  registerMcpServer: async (config: MCPServerConfig) => {
    set({ isLoadingMcp: true })
    try {
      await api.registerMCPServer(config)
      const servers = await api.listMCPServers()
      const tools = await api.listMCPTools()
      set({ mcpServers: servers, mcpTools: tools, isLoadingMcp: false })
    } catch (err) {
      console.error('Failed to register MCP server:', err)
      set({ isLoadingMcp: false })
      throw err
    }
  },

  deleteMcpServer: async (serverId: string) => {
    set({ isLoadingMcp: true })
    try {
      await api.deleteMCPServer(serverId)
      const servers = await api.listMCPServers()
      const tools = await api.listMCPTools()
      set({ mcpServers: servers, mcpTools: tools, isLoadingMcp: false })
    } catch (err) {
      console.error('Failed to delete MCP server:', err)
      set({ isLoadingMcp: false })
      throw err
    }
  },

  discoverMcpTools: async (serverId: string) => {
    set({ isLoadingMcp: true })
    try {
      await api.discoverMCPTools(serverId)
      const servers = await api.listMCPServers()
      const tools = await api.listMCPTools()
      set({ mcpServers: servers, mcpTools: tools, isLoadingMcp: false })
    } catch (err) {
      console.error(`Failed to discover tools for server ${serverId}:`, err)
      set({ isLoadingMcp: false })
      throw err
    }
  },

  loadMcpTools: async (serverId?: string) => {
    set({ isLoadingMcp: true })
    try {
      const tools = await api.listMCPTools(serverId)
      set({ mcpTools: tools, isLoadingMcp: false })
    } catch (err) {
      console.error('Failed to load MCP tools:', err)
      set({ isLoadingMcp: false })
    }
  },

  callMcpTool: async (request: MCPToolCallRequest) => {
    try {
      return await api.callMCPTool(request)
    } catch (err: any) {
      console.error('Error executing MCP tool call:', err)
      return {
        tool_name: request.tool_name,
        server_id: request.server_id || 'unknown',
        success: false,
        error: err?.message || String(err),
        execution_time_ms: 0,
      }
    }
  },
}))
