export type NodeType =
  | 'Start'
  | 'End'
  | 'Agent'
  | 'Human Approval'
  | 'Condition'
  | 'Tool'
  | 'Subgraph'
  | 'Parallel'
  | 'Join'

export type NodeExecutionStatus = 'idle' | 'running' | 'success' | 'failed' | 'waiting_approval'

export type RunStatus = 'pending' | 'running' | 'waiting_approval' | 'completed' | 'failed' | 'cancelled'

export interface Position {
  x: number
  y: number
}

export interface NodeDefinition {
  id: string
  name: string
  type: NodeType
  position: Position
  agent_id?: string
  tool_name?: string
  condition_expr?: string
  human_approval_message?: string
  subgraph_id?: string
  config?: Record<string, any>
}

export interface EdgeDefinition {
  id: string
  source: string
  target: string
  label?: string
  condition_value?: string
}

export interface WorkflowDefinition {
  id: string
  name: string
  description?: string
  version?: string
  nodes: NodeDefinition[]
  edges: EdgeDefinition[]
  created_at?: string
  updated_at?: string
}

export interface LLMConfig {
  provider: string
  model: string
  temperature: number
  max_tokens: number
  api_base_url?: string
}

export interface AgentDefinition {
  id: string
  name: string
  role: string
  description: string
  version?: string
  llm_config: LLMConfig
  system_prompt: string
  skills: string[]
  tools?: string[]
  mcp_servers?: string[]
}

export interface SkillMetadata {
  name?: string
  description?: string
  category?: string
  version?: string
  author?: string
  tags?: string[]
  inputs?: Record<string, any>
  outputs?: Record<string, any>
  tools?: string[]
  dependencies?: string[]
}

export interface SkillDefinition {
  name: string
  description: string
  version?: string
  metadata: SkillMetadata
  instructions: string
  scripts?: Record<string, string>
  templates?: Record<string, string>
  references?: Record<string, string>
}

export interface HumanApprovalRequest {
  node_id: string
  prompt_message: string
  context: Record<string, any>
  created_at?: string
}

export interface RunState {
  run_id: string
  workflow_id: string
  status: RunStatus
  current_node_id?: string
  pending_approval?: HumanApprovalRequest
  created_at?: string
  started_at?: string
  completed_at?: string
  error?: string
  metrics?: {
    total_tokens?: number
    execution_time_seconds?: number
  }
  outputs?: Record<string, any>
  state_data?: Record<string, any>
}

export type ArtifactType =
  | 'specification'
  | 'architecture'
  | 'tech_plan'
  | 'code_diff'
  | 'test_report'
  | 'security_report'
  | 'deployment_manifest'
  | 'generic'

export interface ArtifactMetadata {
  id: string
  run_id: string
  node_id: string
  name: string
  artifact_type: ArtifactType
  size_bytes: number
  created_at: string
}

export interface Artifact extends ArtifactMetadata {
  content: any
}
