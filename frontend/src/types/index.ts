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

// Model Context Protocol (MCP) Types
export type MCPServerTransport = 'stdio' | 'sse' | 'http'
export type MCPServerStatus = 'disconnected' | 'connected' | 'error' | 'disabled'

export interface MCPServerConfig {
  id: string
  name: string
  description?: string
  transport: MCPServerTransport
  command?: string
  args?: string[]
  env?: Record<string, string>
  url?: string
  timeout?: number
  enabled?: boolean
}

export interface MCPToolDefinition {
  name: string
  original_name: string
  server_id: string
  description: string
  input_schema: Record<string, any>
}

export interface MCPServerInfo {
  config: MCPServerConfig
  status: MCPServerStatus
  error_message?: string
  tools: MCPToolDefinition[]
  last_connected?: string
}

export interface MCPToolCallRequest {
  server_id?: string
  tool_name: string
  arguments: Record<string, any>
}

export interface MCPToolCallResult {
  tool_name: string
  server_id: string
  success: boolean
  result?: any
  error?: string
  execution_time_ms: number
}

export type GitProvider = 'github' | 'gitlab' | 'local'

export interface GitRepoStatus {
  repo_path: string
  branch: string
  is_git_repo: boolean
  clean: boolean
  ahead: number
  behind: number
  staged_files: string[]
  unstaged_files: string[]
  untracked_files: string[]
  last_commit_sha?: string | null
  last_commit_message?: string | null
  remotes: Record<string, string>
}

export interface GitBranchRequest {
  repo_path: string
  branch_name: string
  create_new?: boolean
  from_branch?: string
}

export interface GitCommitRequest {
  repo_path: string
  message: string
  files?: string[]
  author_name?: string
  author_email?: string
}

export interface GitPushRequest {
  repo_path: string
  remote?: string
  branch?: string
  set_upstream?: boolean
  force?: boolean
}

export interface GitPullRequestCreate {
  repo_path: string
  title: string
  body?: string
  source_branch: string
  target_branch?: string
  provider?: GitProvider
  draft?: boolean
  labels?: string[]
  reviewers?: string[]
}

export interface GitPullRequestResult {
  id?: string | number | null
  number?: number | null
  url: string
  title: string
  source_branch: string
  target_branch: string
  state: string
  provider: GitProvider
  mock: boolean
  details?: Record<string, any>
}
