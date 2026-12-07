import type {
  WorkflowDefinition,
  AgentDefinition,
  SkillDefinition,
  RunState,
  ArtifactMetadata,
  Artifact,
  MCPServerConfig,
  MCPServerInfo,
  MCPToolDefinition,
  MCPToolCallRequest,
  MCPToolCallResult,
  GitRepoStatus,
  GitBranchRequest,
  GitCommitRequest,
  GitPushRequest,
  GitPullRequestCreate,
  GitPullRequestResult,
  CodePatchPlan,
  PatchExecutionResult,
  RollbackRequest,
  RollbackResult,
  TDDCodeDeliveryOutput,
  DockerDaemonStatus,
  SandboxExecutionRequest,
  SandboxExecutionResult,
  CIProvider,
  CIProviderStatus,
  PipelineTriggerRequest,
  PipelineRun,
  PipelineLogs,
  SonarQubeQualityGate,
} from '../types'

const BASE_URL = '/api'

export const api = {
  // Workflows
  async listWorkflows(): Promise<WorkflowDefinition[]> {
    const res = await fetch(`${BASE_URL}/workflows`)
    if (!res.ok) throw new Error('Failed to fetch workflows')
    return res.json()
  },

  async getWorkflow(id: string): Promise<WorkflowDefinition> {
    const res = await fetch(`${BASE_URL}/workflows/${encodeURIComponent(id)}`)
    if (!res.ok) throw new Error(`Failed to fetch workflow ${id}`)
    return res.json()
  },

  async saveWorkflow(wf: WorkflowDefinition): Promise<WorkflowDefinition> {
    const res = await fetch(`${BASE_URL}/workflows`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(wf),
    })
    if (!res.ok) throw new Error('Failed to save workflow')
    return res.json()
  },

  async deleteWorkflow(id: string): Promise<void> {
    const res = await fetch(`${BASE_URL}/workflows/${encodeURIComponent(id)}`, {
      method: 'DELETE',
    })
    if (!res.ok) throw new Error('Failed to delete workflow')
  },

  async exportWorkflow(id: string, format: 'json' | 'yaml' = 'json'): Promise<string> {
    const res = await fetch(`${BASE_URL}/workflows/${encodeURIComponent(id)}/export/${format}`)
    if (!res.ok) throw new Error('Failed to export workflow')
    return res.text()
  },

  async importWorkflow(format: 'json' | 'yaml', content: string): Promise<WorkflowDefinition> {
    const res = await fetch(`${BASE_URL}/workflows/import/${format}`, {
      method: 'POST',
      headers: { 'Content-Type': 'text/plain' },
      body: content,
    })
    if (!res.ok) throw new Error('Failed to import workflow')
    return res.json()
  },

  // Agents
  async listAgents(): Promise<AgentDefinition[]> {
    const res = await fetch(`${BASE_URL}/agents`)
    if (!res.ok) throw new Error('Failed to fetch agents')
    return res.json()
  },

  async getAgent(id: string): Promise<AgentDefinition> {
    const res = await fetch(`${BASE_URL}/agents/${encodeURIComponent(id)}`)
    if (!res.ok) throw new Error(`Failed to fetch agent ${id}`)
    return res.json()
  },

  async saveAgent(agent: AgentDefinition): Promise<AgentDefinition> {
    const res = await fetch(`${BASE_URL}/agents`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(agent),
    })
    if (!res.ok) throw new Error('Failed to save agent')
    return res.json()
  },

  async deleteAgent(id: string): Promise<void> {
    const res = await fetch(`${BASE_URL}/agents/${encodeURIComponent(id)}`, {
      method: 'DELETE',
    })
    if (!res.ok) throw new Error('Failed to delete agent')
  },

  // Skills
  async listSkills(): Promise<SkillDefinition[]> {
    const res = await fetch(`${BASE_URL}/skills`)
    if (!res.ok) throw new Error('Failed to fetch skills')
    return res.json()
  },

  async getSkill(name: string): Promise<SkillDefinition> {
    const res = await fetch(`${BASE_URL}/skills/${encodeURIComponent(name)}`)
    if (!res.ok) throw new Error(`Failed to fetch skill ${name}`)
    return res.json()
  },

  async getRawSkill(name: string): Promise<string> {
    const res = await fetch(`${BASE_URL}/skills/${encodeURIComponent(name)}/raw`)
    if (!res.ok) throw new Error(`Failed to fetch raw skill ${name}`)
    return res.text()
  },

  async saveSkill(skill: SkillDefinition): Promise<SkillDefinition> {
    const res = await fetch(`${BASE_URL}/skills`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(skill),
    })
    if (!res.ok) throw new Error('Failed to save skill')
    return res.json()
  },

  async deleteSkill(name: string): Promise<void> {
    const res = await fetch(`${BASE_URL}/skills/${encodeURIComponent(name)}`, {
      method: 'DELETE',
    })
    if (!res.ok) throw new Error('Failed to delete skill')
  },

  // Runs
  async listRuns(): Promise<RunState[]> {
    const res = await fetch(`${BASE_URL}/runs`)
    if (!res.ok) throw new Error('Failed to fetch runs')
    return res.json()
  },

  async getRun(id: string): Promise<RunState> {
    const res = await fetch(`${BASE_URL}/runs/${encodeURIComponent(id)}`)
    if (!res.ok) throw new Error(`Failed to fetch run ${id}`)
    return res.json()
  },

  async createRun(workflowId: string, initialVariables: Record<string, any> = {}): Promise<RunState> {
    const res = await fetch(`${BASE_URL}/runs`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ workflow_id: workflowId, initial_variables: initialVariables }),
    })
    if (!res.ok) throw new Error('Failed to create run')
    return res.json()
  },

  async startRun(runId: string): Promise<void> {
    const res = await fetch(`${BASE_URL}/runs/${encodeURIComponent(runId)}/start`, {
      method: 'POST',
    })
    if (!res.ok) throw new Error('Failed to start run')
  },

  async cancelRun(runId: string): Promise<RunState> {
    const res = await fetch(`${BASE_URL}/runs/${encodeURIComponent(runId)}/cancel`, {
      method: 'POST',
    })
    if (!res.ok) throw new Error('Failed to cancel run')
    return res.json()
  },

  async approveRun(runId: string, decision: 'approved' | 'rejected', feedback = ''): Promise<RunState> {
    const res = await fetch(`${BASE_URL}/runs/${encodeURIComponent(runId)}/approve`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ decision, feedback }),
    })
    if (!res.ok) throw new Error('Failed to submit approval')
    return res.json()
  },

  // Artifacts
  async listArtifacts(runId: string): Promise<ArtifactMetadata[]> {
    const res = await fetch(`${BASE_URL}/runs/${encodeURIComponent(runId)}/artifacts`)
    if (!res.ok) throw new Error(`Failed to fetch artifacts for run ${runId}`)
    return res.json()
  },

  async getArtifact(runId: string, artifactId: string): Promise<Artifact> {
    const res = await fetch(
      `${BASE_URL}/runs/${encodeURIComponent(runId)}/artifacts/${encodeURIComponent(artifactId)}`
    )
    if (!res.ok) throw new Error(`Failed to fetch artifact ${artifactId}`)
    return res.json()
  },

  // Model Context Protocol (MCP)
  async listMCPServers(): Promise<MCPServerInfo[]> {
    const res = await fetch(`${BASE_URL}/mcp/servers`)
    if (!res.ok) throw new Error('Failed to fetch MCP servers')
    return res.json()
  },

  async registerMCPServer(config: MCPServerConfig): Promise<MCPServerInfo> {
    const res = await fetch(`${BASE_URL}/mcp/servers`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(config),
    })
    if (!res.ok) throw new Error('Failed to register MCP server')
    return res.json()
  },

  async deleteMCPServer(serverId: string): Promise<void> {
    const res = await fetch(`${BASE_URL}/mcp/servers/${encodeURIComponent(serverId)}`, {
      method: 'DELETE',
    })
    if (!res.ok) throw new Error(`Failed to delete MCP server ${serverId}`)
  },

  async discoverMCPTools(serverId: string): Promise<MCPToolDefinition[]> {
    const res = await fetch(`${BASE_URL}/mcp/servers/${encodeURIComponent(serverId)}/discover`, {
      method: 'POST',
    })
    if (!res.ok) throw new Error(`Failed to discover tools for server ${serverId}`)
    return res.json()
  },

  async listMCPTools(serverId?: string): Promise<MCPToolDefinition[]> {
    const url = serverId
      ? `${BASE_URL}/mcp/tools?server_id=${encodeURIComponent(serverId)}`
      : `${BASE_URL}/mcp/tools`
    const res = await fetch(url)
    if (!res.ok) throw new Error('Failed to fetch MCP tools')
    return res.json()
  },

  async callMCPTool(request: MCPToolCallRequest): Promise<MCPToolCallResult> {
    const res = await fetch(`${BASE_URL}/mcp/tools/call`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(request),
    })
    if (!res.ok) throw new Error('Failed to call MCP tool')
    return res.json()
  },

  // Git & Forge
  async getGitStatus(repoPath?: string): Promise<GitRepoStatus> {
    const url = repoPath
      ? `${BASE_URL}/git/status?repo_path=${encodeURIComponent(repoPath)}`
      : `${BASE_URL}/git/status?repo_path=.`
    const res = await fetch(url)
    if (!res.ok) throw new Error('Failed to get Git status')
    return res.json()
  },

  async gitBranch(request: GitBranchRequest): Promise<any> {
    const res = await fetch(`${BASE_URL}/git/branch`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(request),
    })
    if (!res.ok) throw new Error('Failed to checkout or create branch')
    return res.json()
  },

  async gitCommit(request: GitCommitRequest): Promise<any> {
    const res = await fetch(`${BASE_URL}/git/commit`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(request),
    })
    if (!res.ok) throw new Error('Failed to commit changes')
    return res.json()
  },

  async gitPush(request: GitPushRequest): Promise<any> {
    const res = await fetch(`${BASE_URL}/git/push`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(request),
    })
    if (!res.ok) throw new Error('Failed to push branch')
    return res.json()
  },

  async createPullRequest(request: GitPullRequestCreate): Promise<GitPullRequestResult> {
    const res = await fetch(`${BASE_URL}/git/pr`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(request),
    })
    if (!res.ok) throw new Error('Failed to create Pull Request')
    return res.json()
  },

  // TDD & Patch Engine
  async validatePatchPlan(plan: CodePatchPlan): Promise<PatchExecutionResult> {
    const res = await fetch(`${BASE_URL}/tdd/validate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(plan),
    })
    if (!res.ok) {
      const err = await res.json().catch(() => ({}))
      throw new Error(err.detail?.message || 'Patch validation failed')
    }
    return res.json()
  },

  async applyPatchPlan(plan: CodePatchPlan): Promise<PatchExecutionResult> {
    const res = await fetch(`${BASE_URL}/tdd/apply`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(plan),
    })
    if (!res.ok) {
      const err = await res.json().catch(() => ({}))
      throw new Error(err.detail?.message || 'Failed to apply patch plan')
    }
    return res.json()
  },

  async rollbackPatch(request: RollbackRequest): Promise<RollbackResult> {
    const res = await fetch(`${BASE_URL}/tdd/rollback`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(request),
    })
    if (!res.ok) throw new Error('Failed to rollback patches')
    return res.json()
  },

  async planFromTDDDelivery(delivery: TDDCodeDeliveryOutput, baseDir = '.', dryRun = false): Promise<CodePatchPlan> {
    const res = await fetch(`${BASE_URL}/tdd/from-delivery?base_dir=${encodeURIComponent(baseDir)}&dry_run=${dryRun}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(delivery),
    })
    if (!res.ok) throw new Error('Failed to convert TDD delivery to patch plan')
    return res.json()
  },

  // Sandbox Test Runner
  async getSandboxStatus(): Promise<DockerDaemonStatus> {
    const res = await fetch(`${BASE_URL}/sandbox/status`)
    if (!res.ok) throw new Error('Failed to fetch sandbox status')
    return res.json()
  },

  async runSandbox(request: SandboxExecutionRequest): Promise<SandboxExecutionResult> {
    const res = await fetch(`${BASE_URL}/sandbox/run`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(request),
    })
    if (!res.ok) {
      const err = await res.json().catch(() => ({}))
      throw new Error(err.detail || 'Sandbox test execution failed')
    }
    return res.json()
  },

  async runPytest(request: Partial<SandboxExecutionRequest>): Promise<SandboxExecutionResult> {
    const res = await fetch(`${BASE_URL}/sandbox/run-pytest`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(request),
    })
    if (!res.ok) {
      const err = await res.json().catch(() => ({}))
      throw new Error(err.detail || 'Pytest sandbox execution failed')
    }
    return res.json()
  },

  async runNpmTest(request: Partial<SandboxExecutionRequest>): Promise<SandboxExecutionResult> {
    const res = await fetch(`${BASE_URL}/sandbox/run-npm`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(request),
    })
    if (!res.ok) {
      const err = await res.json().catch(() => ({}))
      throw new Error(err.detail || 'npm test sandbox execution failed')
    }
    return res.json()
  },

  // CI/CD Connectors
  async getCICDStatus(): Promise<CIProviderStatus[]> {
    const res = await fetch(`${BASE_URL}/cicd/status`)
    if (!res.ok) throw new Error('Failed to fetch CI/CD status')
    return res.json()
  },

  async triggerPipeline(request: PipelineTriggerRequest): Promise<PipelineRun> {
    const res = await fetch(`${BASE_URL}/cicd/trigger`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(request),
    })
    if (!res.ok) {
      const err = await res.json().catch(() => ({}))
      throw new Error(err.detail || 'Failed to trigger pipeline')
    }
    return res.json()
  },

  async getPipelineStatus(
    provider: CIProvider,
    runId: string,
    repoOrProject: string,
    token?: string,
    baseUrl?: string
  ): Promise<PipelineRun> {
    const params = new URLSearchParams({ repo_or_project: repoOrProject })
    if (token) params.set('token', token)
    if (baseUrl) params.set('base_url', baseUrl)

    const res = await fetch(`${BASE_URL}/cicd/pipeline/${provider}/${runId}?${params.toString()}`)
    if (!res.ok) throw new Error('Failed to fetch pipeline status')
    return res.json()
  },

  async getPipelineLogs(
    provider: CIProvider,
    runId: string,
    repoOrProject: string,
    token?: string,
    baseUrl?: string
  ): Promise<PipelineLogs> {
    const params = new URLSearchParams({ repo_or_project: repoOrProject })
    if (token) params.set('token', token)
    if (baseUrl) params.set('base_url', baseUrl)

    const res = await fetch(`${BASE_URL}/cicd/pipeline/${provider}/${runId}/logs?${params.toString()}`)
    if (!res.ok) throw new Error('Failed to fetch pipeline logs')
    return res.json()
  },

  async cancelPipeline(
    provider: CIProvider,
    runId: string,
    repoOrProject: string,
    token?: string,
    baseUrl?: string
  ): Promise<{ cancelled: boolean }> {
    const res = await fetch(`${BASE_URL}/cicd/pipeline/${provider}/${runId}/cancel`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        repo_or_project: repoOrProject,
        token: token || null,
        base_url: baseUrl || null,
      }),
    })
    if (!res.ok) throw new Error('Failed to cancel pipeline')
    return res.json()
  },

  async getSonarQualityGate(
    projectKey: string,
    token?: string,
    baseUrl?: string,
    runId?: string,
    createArtifact: boolean = true
  ): Promise<SonarQubeQualityGate> {
    const params = new URLSearchParams({
      project_key: projectKey,
      create_artifact: String(createArtifact),
    })
    if (token) params.set('token', token)
    if (baseUrl) params.set('base_url', baseUrl)
    if (runId) params.set('run_id', runId)

    const res = await fetch(`${BASE_URL}/cicd/sonarqube/quality-gate?${params.toString()}`)
    if (!res.ok) {
      const err = await res.json().catch(() => ({}))
      throw new Error(err.detail || 'Failed to fetch SonarQube quality gate')
    }
    return res.json()
  },
}
