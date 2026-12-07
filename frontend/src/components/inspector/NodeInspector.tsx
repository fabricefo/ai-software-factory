import React from 'react'
import {
  X,
  Trash2,
  Bot,
  Play,
  CheckCircle2,
  GitBranch,
  UserCheck,
  Code2,
  Cpu,
  Sparkles,
  Layers,
  Settings2,
  Plus,
  Minus,
  Eye,
  FileCode,
  FolderCheck,
  Server,
} from 'lucide-react'
import { useFactoryStore } from '../../store/useFactoryStore'

export const NodeInspector: React.FC = () => {
  const selectedNodeId = useFactoryStore((state) => state.selectedNodeId)
  const setSelectedNodeId = useFactoryStore((state) => state.setSelectedNodeId)
  const nodes = useFactoryStore((state) => state.nodes)
  const updateNodeData = useFactoryStore((state) => state.updateNodeData)
  const removeNode = useFactoryStore((state) => state.removeNode)
  const activeWorkflow = useFactoryStore((state) => state.activeWorkflow)
  const updateWorkflowMeta = useFactoryStore((state) => state.updateWorkflowMeta)
  const agents = useFactoryStore((state) => state.agents)
  const skills = useFactoryStore((state) => state.skills)
  const mcpServers = useFactoryStore((state) => state.mcpServers)
  const mcpTools = useFactoryStore((state) => state.mcpTools)
  const activeRun = useFactoryStore((state) => state.activeRun)
  const artifactsByRun = useFactoryStore((state) => state.artifactsByRun)
  const selectArtifact = useFactoryStore((state) => state.selectArtifact)

  const selectedNode = nodes.find((n) => n.id === selectedNodeId)

  if (!selectedNode) {
    // Show Workflow Global Properties
    return (
      <aside className="flex h-full w-80 flex-col border-l border-slate-800 bg-slate-900/95 backdrop-blur select-none">
        <div className="border-b border-slate-800 p-4">
          <div className="flex items-center gap-2 text-sm font-semibold text-slate-100">
            <Settings2 className="h-4 w-4 text-sky-400" />
            <span>Propriétés du Workflow</span>
          </div>
          <p className="mt-1 text-xs text-slate-400">
            Configuration globale du pipeline
          </p>
        </div>

        <div className="flex-1 overflow-y-auto p-4 space-y-4">
          <div>
            <label className="block text-xs font-medium text-slate-300">
              Identifiant (ID)
            </label>
            <input
              type="text"
              readOnly
              value={activeWorkflow?.id || ''}
              className="mt-1 w-full rounded-lg border border-slate-800 bg-slate-950/50 px-3 py-1.5 text-xs text-slate-400 font-mono"
            />
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-300">
              Nom du Workflow
            </label>
            <input
              type="text"
              value={activeWorkflow?.name || ''}
              onChange={(e) => updateWorkflowMeta({ name: e.target.value })}
              className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-1.5 text-xs text-slate-100 focus:border-sky-500 focus:outline-none"
              placeholder="Ex: Architecture to Code"
            />
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-300">
              Description
            </label>
            <textarea
              rows={3}
              value={activeWorkflow?.description || ''}
              onChange={(e) => updateWorkflowMeta({ description: e.target.value })}
              className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-1.5 text-xs text-slate-100 focus:border-sky-500 focus:outline-none"
              placeholder="Décrivez l'objectif du workflow..."
            />
          </div>

          <div className="rounded-xl border border-slate-800/80 bg-slate-950/40 p-3 space-y-2">
            <div className="flex items-center gap-2 text-xs font-semibold text-slate-300">
              <Layers className="h-3.5 w-3.5 text-sky-400" />
              <span>Résumé du graphe</span>
            </div>
            <div className="flex justify-between text-xs text-slate-400">
              <span>Nœuds actifs :</span>
              <span className="font-mono text-slate-200">
                {activeWorkflow?.nodes.length || nodes.length}
              </span>
            </div>
            <div className="flex justify-between text-xs text-slate-400">
              <span>Transitions (Edges) :</span>
              <span className="font-mono text-slate-200">
                {activeWorkflow?.edges.length || 0}
              </span>
            </div>
          </div>
        </div>
      </aside>
    )
  }

  // Selected Node Inspector
  const nodeData = (selectedNode.data || {}) as Record<string, any>
  const nodeType = (nodeData.type as string) || selectedNode.type || 'control'

  const handleApplyAgentTemplate = (agentId: string) => {
    const ag = agents.find((a) => a.id === agentId)
    if (!ag) return

    updateNodeData(selectedNode.id, {
      agent_id: ag.id,
      name: ag.name,
      label: ag.name,
      config: {
        ...(nodeData.config || {}),
        role: ag.role,
        system_prompt: ag.system_prompt,
        skills: ag.skills,
        llm: ag.llm_config,
      },
    })
  }

  const handleToggleSkill = (skillName: string) => {
    const currentSkills: string[] = nodeData.config?.skills || []
    let updatedSkills: string[]
    if (currentSkills.includes(skillName)) {
      updatedSkills = currentSkills.filter((s) => s !== skillName)
    } else {
      updatedSkills = [...currentSkills, skillName]
    }

    updateNodeData(selectedNode.id, {
      config: {
        ...(nodeData.config || {}),
        skills: updatedSkills,
      },
    })
  }

  const handleToggleMcpTool = (toolName: string) => {
    const currentTools: string[] = nodeData.config?.tools || []
    let updatedTools: string[]
    if (currentTools.includes(toolName)) {
      updatedTools = currentTools.filter((t) => t !== toolName)
    } else {
      updatedTools = [...currentTools, toolName]
    }

    updateNodeData(selectedNode.id, {
      config: {
        ...(nodeData.config || {}),
        tools: updatedTools,
      },
    })
  }

  return (
    <aside className="flex h-full w-80 flex-col border-l border-slate-800 bg-slate-900/95 backdrop-blur">
      {/* Top Header */}
      <div className="flex items-center justify-between border-b border-slate-800 p-3.5">
        <div className="flex items-center gap-2 overflow-hidden">
          {(nodeType === 'Agent' || nodeType === 'agent' || nodeType === 'agentNode') && (
            <Bot className="h-4 w-4 text-sky-400 shrink-0" />
          )}
          {(nodeType === 'Start' || nodeType === 'start') && (
            <Play className="h-4 w-4 text-emerald-400 shrink-0" />
          )}
          {(nodeType === 'End' || nodeType === 'end') && (
            <CheckCircle2 className="h-4 w-4 text-rose-400 shrink-0" />
          )}
          {(nodeType === 'Condition' || nodeType === 'condition' || nodeType === 'conditionNode') && (
            <GitBranch className="h-4 w-4 text-violet-400 shrink-0" />
          )}
          {(nodeType === 'Human Approval' || nodeType === 'human_approval' || nodeType === 'approvalNode') && (
            <UserCheck className="h-4 w-4 text-amber-400 shrink-0" />
          )}
          {nodeType === 'code_sandbox' && (
            <Code2 className="h-4 w-4 text-teal-400 shrink-0" />
          )}
          <span className="truncate text-sm font-semibold text-slate-100">
            {nodeData.name || nodeData.label || selectedNode.id}
          </span>
        </div>
        <div className="flex items-center gap-1">
          <button
            onClick={() => removeNode(selectedNode.id)}
            title="Supprimer ce nœud"
            className="rounded p-1 text-slate-400 hover:bg-rose-500/10 hover:text-rose-400"
          >
            <Trash2 className="h-4 w-4" />
          </button>
          <button
            onClick={() => setSelectedNodeId(null)}
            title="Fermer l'inspecteur"
            className="rounded p-1 text-slate-400 hover:bg-slate-800 hover:text-white"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
      </div>

      {/* Form Content */}
      <div className="flex-1 overflow-y-auto p-3.5 space-y-4">
        {/* Node Label / Name */}
        <div>
          <label className="block text-xs font-medium text-slate-300">
            Libellé du nœud
          </label>
          <input
            type="text"
            value={nodeData.name || nodeData.label || ''}
            onChange={(e) =>
              updateNodeData(selectedNode.id, {
                name: e.target.value,
                label: e.target.value,
              })
            }
            className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-1.5 text-xs text-slate-100 focus:border-sky-500 focus:outline-none"
          />
        </div>

        {/* Live Node Artifacts (if available from active run) */}
        {(() => {
          const nodeArtifacts =
            (activeRun?.run_id &&
              artifactsByRun[activeRun.run_id]?.filter((a) => a.node_id === selectedNode.id)) ||
            []
          if (nodeArtifacts.length === 0) return null

          return (
            <div className="rounded-xl border border-sky-500/30 bg-sky-950/20 p-3 space-y-2">
              <div className="flex items-center gap-1.5 text-xs font-semibold text-sky-300">
                <FolderCheck className="h-4 w-4 text-sky-400" />
                <span>Livrable(s) généré(s)</span>
              </div>
              <div className="space-y-1.5">
                {nodeArtifacts.map((art) => (
                  <button
                    key={art.id}
                    onClick={() => selectArtifact(art.run_id, art.id)}
                    className="flex w-full items-center justify-between rounded-lg border border-slate-800 bg-slate-900/80 px-2.5 py-1.5 text-left text-xs hover:border-sky-500/50 hover:bg-slate-800 transition"
                  >
                    <div className="flex items-center gap-2 truncate">
                      <FileCode className="h-3.5 w-3.5 text-sky-400 shrink-0" />
                      <span className="font-mono text-[11px] text-slate-200 truncate">
                        {art.name || art.id}
                      </span>
                    </div>
                    <Eye className="h-3.5 w-3.5 text-slate-400 group-hover:text-sky-300 shrink-0 ml-1" />
                  </button>
                ))}
              </div>
            </div>
          )
        })()}

        {/* --- AGENT SPECIFIC FIELDS --- */}
        {(nodeType === 'Agent' || nodeType === 'agent' || nodeType === 'agentNode') && (
          <>
            {/* Agent Template Picker */}
            <div>
              <label className="block text-xs font-medium text-slate-300">
                Agent prédéfini (Catalogue)
              </label>
              <select
                value={nodeData.agent_id || ''}
                onChange={(e) => handleApplyAgentTemplate(e.target.value)}
                className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-2.5 py-1.5 text-xs text-slate-200 focus:border-sky-500 focus:outline-none"
              >
                <option value="">-- Personnalisé --</option>
                {agents.map((ag) => (
                  <option key={ag.id} value={ag.id}>
                    {ag.name} ({ag.role})
                  </option>
                ))}
              </select>
            </div>

            {/* Role */}
            <div>
              <label className="block text-xs font-medium text-slate-300">
                Rôle / Titre opérationnel
              </label>
              <input
                type="text"
                value={nodeData.config?.role || ''}
                onChange={(e) =>
                  updateNodeData(selectedNode.id, {
                    config: { ...(nodeData.config || {}), role: e.target.value },
                  })
                }
                className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-1.5 text-xs text-slate-100 focus:border-sky-500 focus:outline-none"
                placeholder="Ex: Architecte Logiciel"
              />
            </div>

            {/* System Prompt */}
            <div>
              <label className="block text-xs font-medium text-slate-300">
                System Prompt / Instructions
              </label>
              <textarea
                rows={5}
                value={nodeData.config?.system_prompt || ''}
                onChange={(e) =>
                  updateNodeData(selectedNode.id, {
                    config: { ...(nodeData.config || {}), system_prompt: e.target.value },
                  })
                }
                className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 p-2.5 font-mono text-[11px] text-slate-200 focus:border-sky-500 focus:outline-none"
                placeholder="Tu es un agent expert..."
              />
            </div>

            {/* LLM Model Config */}
            <div className="rounded-xl border border-slate-800 bg-slate-950/60 p-3 space-y-3">
              <div className="flex items-center gap-1.5 text-xs font-semibold text-slate-200">
                <Cpu className="h-3.5 w-3.5 text-sky-400" />
                <span>Modèle LLM</span>
              </div>

              <div>
                <label className="block text-[11px] text-slate-400">Provider</label>
                <select
                  value={nodeData.config?.llm?.provider || 'anthropic'}
                  onChange={(e) =>
                    updateNodeData(selectedNode.id, {
                      config: {
                        ...(nodeData.config || {}),
                        llm: {
                          ...(nodeData.config?.llm || {}),
                          provider: e.target.value,
                        },
                      },
                    })
                  }
                  className="mt-1 w-full rounded border border-slate-700 bg-slate-900 px-2 py-1 text-xs text-slate-200"
                >
                  <option value="anthropic">Anthropic</option>
                  <option value="openai">OpenAI</option>
                  <option value="google">Google Gemini</option>
                  <option value="ollama">Ollama (Local)</option>
                </select>
              </div>

              <div>
                <label className="block text-[11px] text-slate-400">Modèle</label>
                <input
                  type="text"
                  value={nodeData.config?.llm?.model || 'claude-3-7-sonnet-20250219'}
                  onChange={(e) =>
                    updateNodeData(selectedNode.id, {
                      config: {
                        ...(nodeData.config || {}),
                        llm: {
                          ...(nodeData.config?.llm || {}),
                          model: e.target.value,
                        },
                      },
                    })
                  }
                  className="mt-1 w-full rounded border border-slate-700 bg-slate-900 px-2 py-1 font-mono text-xs text-slate-200"
                />
              </div>

              <div className="grid grid-cols-2 gap-2">
                <div>
                  <label className="block text-[11px] text-slate-400">
                    Temp: {nodeData.config?.llm?.temperature ?? 0.2}
                  </label>
                  <input
                    type="range"
                    min="0"
                    max="1"
                    step="0.05"
                    value={nodeData.config?.llm?.temperature ?? 0.2}
                    onChange={(e) =>
                      updateNodeData(selectedNode.id, {
                        config: {
                          ...(nodeData.config || {}),
                          llm: {
                            ...(nodeData.config?.llm || {}),
                            temperature: parseFloat(e.target.value),
                          },
                        },
                      })
                    }
                    className="mt-1 w-full accent-sky-500"
                  />
                </div>
                <div>
                  <label className="block text-[11px] text-slate-400">Max Tokens</label>
                  <input
                    type="number"
                    value={nodeData.config?.llm?.max_tokens ?? 4096}
                    onChange={(e) =>
                      updateNodeData(selectedNode.id, {
                        config: {
                          ...(nodeData.config || {}),
                          llm: {
                            ...(nodeData.config?.llm || {}),
                            max_tokens: parseInt(e.target.value) || 2048,
                          },
                        },
                      })
                    }
                    className="mt-1 w-full rounded border border-slate-700 bg-slate-900 px-2 py-1 text-xs text-slate-200"
                  />
                </div>
              </div>
            </div>

            {/* Linked Skills */}
            <div>
              <div className="flex items-center justify-between mb-1.5">
                <label className="text-xs font-medium text-slate-300 flex items-center gap-1.5">
                  <Sparkles className="h-3.5 w-3.5 text-violet-400" />
                  <span>Skills Hermes liées</span>
                </label>
                <span className="text-[10px] text-slate-500">
                  {nodeData.config?.skills?.length || 0} sélectionnée(s)
                </span>
              </div>

              <div className="space-y-1.5 max-h-40 overflow-y-auto rounded-lg border border-slate-800 bg-slate-950/40 p-2">
                {skills.length === 0 ? (
                  <div className="text-center text-[11px] text-slate-500 py-2">
                    Aucune skill disponible
                  </div>
                ) : (
                  skills.map((skill) => {
                    const isLinked = (nodeData.config?.skills || []).includes(skill.name)
                    return (
                      <button
                        key={skill.name}
                        type="button"
                        onClick={() => handleToggleSkill(skill.name)}
                        className={`flex w-full items-center justify-between rounded px-2 py-1 text-left text-xs transition ${
                          isLinked
                            ? 'bg-violet-500/20 text-violet-300 border border-violet-500/40'
                            : 'hover:bg-slate-800 text-slate-400 border border-transparent'
                        }`}
                      >
                        <span className="font-mono text-[11px] truncate">
                          {skill.name}
                        </span>
                        {isLinked ? (
                          <Minus className="h-3 w-3 text-violet-400 shrink-0 ml-1" />
                        ) : (
                          <Plus className="h-3 w-3 text-slate-500 shrink-0 ml-1" />
                        )}
                      </button>
                    )
                  })
                )}
              </div>
            </div>

            {/* Linked MCP Tools */}
            <div>
              <div className="flex items-center justify-between mb-1.5">
                <label className="text-xs font-medium text-slate-300 flex items-center gap-1.5">
                  <Server className="h-3.5 w-3.5 text-sky-400" />
                  <span>Outils MCP connectés</span>
                </label>
                <span className="text-[10px] text-slate-500">
                  {nodeData.config?.tools?.length || 0} sélectionné(s)
                </span>
              </div>

              <div className="space-y-1.5 max-h-40 overflow-y-auto rounded-lg border border-slate-800 bg-slate-950/40 p-2">
                {mcpTools.length === 0 ? (
                  <div className="text-center text-[11px] text-slate-500 py-2">
                    Aucun outil MCP disponible ({mcpServers.length} serveur(s))
                  </div>
                ) : (
                  mcpTools.map((tool) => {
                    const isLinked = (nodeData.config?.tools || []).includes(tool.name)
                    return (
                      <button
                        key={tool.name}
                        type="button"
                        onClick={() => handleToggleMcpTool(tool.name)}
                        className={`flex w-full items-center justify-between rounded px-2 py-1 text-left text-xs transition ${
                          isLinked
                            ? 'bg-sky-500/20 text-sky-300 border border-sky-500/40'
                            : 'hover:bg-slate-800 text-slate-400 border border-transparent'
                        }`}
                      >
                        <div className="truncate pr-1">
                          <span className="font-mono text-[11px] block truncate">
                            {tool.original_name}
                          </span>
                          <span className="text-[9px] text-slate-500 block">
                            {tool.server_id}
                          </span>
                        </div>
                        {isLinked ? (
                          <Minus className="h-3 w-3 text-sky-400 shrink-0 ml-1" />
                        ) : (
                          <Plus className="h-3 w-3 text-slate-500 shrink-0 ml-1" />
                        )}
                      </button>
                    )
                  })
                )}
              </div>
            </div>
          </>
        )}

        {/* --- CONDITION NODE FIELDS --- */}
        {(nodeType === 'Condition' || nodeType === 'condition' || nodeType === 'conditionNode') && (
          <div className="space-y-3">
            <div>
              <label className="block text-xs font-medium text-slate-300">
                Expression d'aiguillage
              </label>
              <input
                type="text"
                value={nodeData.condition_expr || nodeData.config?.expression || ''}
                onChange={(e) =>
                  updateNodeData(selectedNode.id, {
                    condition_expr: e.target.value,
                    config: { ...(nodeData.config || {}), expression: e.target.value },
                  })
                }
                className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-1.5 font-mono text-xs text-violet-300 focus:border-violet-500 focus:outline-none"
                placeholder="Ex: status == 'approved' && score > 80"
              />
              <p className="mt-1 text-[10px] text-slate-400">
                La sortie verte (haut) est activée si True, la rouge (bas) si False.
              </p>
            </div>
          </div>
        )}

        {/* --- HUMAN APPROVAL NODE FIELDS --- */}
        {(nodeType === 'Human Approval' || nodeType === 'human_approval' || nodeType === 'approvalNode') && (
          <div className="space-y-3">
            <div>
              <label className="block text-xs font-medium text-slate-300">
                Consigne de revue humaine (Prompt)
              </label>
              <textarea
                rows={3}
                value={nodeData.human_approval_message || nodeData.config?.prompt || ''}
                onChange={(e) =>
                  updateNodeData(selectedNode.id, {
                    human_approval_message: e.target.value,
                    config: { ...(nodeData.config || {}), prompt: e.target.value },
                  })
                }
                className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-1.5 text-xs text-amber-200 focus:border-amber-500 focus:outline-none"
                placeholder="Ex: Merci de vérifier l'architecture générée avant passage au code."
              />
            </div>
          </div>
        )}

        {/* --- CODE SANDBOX FIELDS --- */}
        {nodeType === 'code_sandbox' && (
          <div className="space-y-3">
            <div>
              <label className="block text-xs font-medium text-slate-300">
                Commande de test / validation
              </label>
              <input
                type="text"
                value={nodeData.config?.command || 'pytest tests/'}
                onChange={(e) =>
                  updateNodeData(selectedNode.id, {
                    config: { ...(nodeData.config || {}), command: e.target.value },
                  })
                }
                className="mt-1 w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-1.5 font-mono text-xs text-teal-300 focus:border-teal-500 focus:outline-none"
              />
            </div>
          </div>
        )}
      </div>
    </aside>
  )
}
