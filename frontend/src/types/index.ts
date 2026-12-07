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

export type PatchAction = 'create' | 'patch' | 'delete'

export interface CodePatchOperation {
  file_path: string
  action: PatchAction
  old_string?: string | null
  new_string?: string | null
  content?: string | null
}

export interface CodePatchPlan {
  title: string
  description?: string | null
  base_dir?: string
  operations: CodePatchOperation[]
  dry_run?: boolean
  validate_syntax?: boolean
}

export interface OperationResult {
  file_path: string
  action: PatchAction
  success: boolean
  diff?: string | null
  original_backup?: string | null
  error?: string | null
}

export interface PatchExecutionResult {
  plan_title: string
  success: boolean
  dry_run: boolean
  applied_count: number
  total_count: number
  operations: OperationResult[]
  syntax_valid: boolean
  syntax_errors: string[]
  message: string
}

export interface RollbackRequest {
  base_dir?: string
  backups: Record<string, string | null>
}

export interface RollbackResult {
  success: boolean
  restored_files: string[]
  deleted_files: string[]
  errors: string[]
}

export interface TDDCodeDeliveryOutput {
  feature_name: string
  test_framework: string
  test_file_path: string
  test_code: string
  source_patches: Array<{
    file_path: string
    action: string
    old_string?: string
    new_string?: string
    content?: string
  }>
  explanation: string
  status: string
}

export type TestFramework = 'pytest' | 'npm_test' | 'jest' | 'vitest' | 'custom'
export type TestStatus = 'passed' | 'failed' | 'skipped' | 'error' | 'timed_out'

export interface TestCaseResult {
  name: string
  file_path?: string | null
  classname?: string | null
  status: TestStatus
  duration_seconds: number
  error_message?: string | null
}

export interface SandboxExecutionRequest {
  framework: TestFramework
  repo_path?: string
  docker_image?: string | null
  test_command?: string | null
  test_files?: string[] | null
  timeout_seconds?: number
  memory_limit?: string
  cpu_limit?: number
  pids_limit?: number
  network_disabled?: boolean
  use_docker?: boolean
  env_vars?: Record<string, string>
  create_artifact?: boolean
  run_id?: string | null
  node_id?: string | null
}

export interface SandboxExecutionResult {
  success: boolean
  framework: TestFramework
  exit_code: number
  duration_seconds: number
  total_tests: number
  passed_count: number
  failed_count: number
  skipped_count: number
  error_count: number
  test_cases: TestCaseResult[]
  stdout: string
  stderr: string
  timed_out: boolean
  memory_limit: string
  cpu_limit: number
  executed_in_docker: boolean
  container_id?: string | null
  artifact_id?: string | null
  details?: Record<string, any>
}

export interface DockerDaemonStatus {
  available: boolean
  version?: string | null
  default_images: Record<string, string>
  error?: string | null
}

export type CIProvider = 'github_actions' | 'jenkins' | 'sonarqube'
export type PipelineStatus = 'queued' | 'in_progress' | 'success' | 'failure' | 'cancelled' | 'unknown'

export interface PipelineTriggerRequest {
  provider: CIProvider
  repo_or_project: string
  ref_or_branch?: string
  workflow_or_job?: string | null
  parameters?: Record<string, any>
  token?: string | null
  base_url?: string | null
  run_id?: string | null
  create_artifact?: boolean
}

export interface PipelineRun {
  id: string
  provider: CIProvider
  name: string
  status: PipelineStatus
  conclusion?: string | null
  html_url?: string | null
  created_at?: string | null
  updated_at?: string | null
  duration_seconds?: number | null
  details?: Record<string, any>
}

export interface PipelineLogs {
  run_id: string
  provider: CIProvider
  logs: string
}

export interface SonarMetric {
  metric: string
  value: string
  status?: string | null
}

export interface SonarQubeQualityGate {
  project_key: string
  status: string
  passed: boolean
  metrics: SonarMetric[]
  url?: string | null
  details?: Record<string, any>
}

export interface CIProviderStatus {
  provider: CIProvider
  available: boolean
  configured: boolean
  details?: string | null
}



