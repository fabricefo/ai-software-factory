import React, { useState } from 'react'
import { Bot, Cpu, Sparkles, Search, ShieldCheck, Terminal } from 'lucide-react'
import { useFactoryStore } from '../store/useFactoryStore'
import type { AgentDefinition } from '../types'

export const AgentsView: React.FC = () => {
  const agents = useFactoryStore((state) => state.agents)
  const [search, setSearch] = useState('')
  const [selectedAgent, setSelectedAgent] = useState<AgentDefinition | null>(
    agents[0] || null
  )

  const filtered = agents.filter(
    (ag) =>
      ag.name.toLowerCase().includes(search.toLowerCase()) ||
      ag.role.toLowerCase().includes(search.toLowerCase()) ||
      ag.id.toLowerCase().includes(search.toLowerCase())
  )

  const active = selectedAgent || filtered[0] || null

  return (
    <div className="flex h-[calc(100vh-3.5rem)] w-full overflow-hidden bg-slate-950 text-slate-100">
      {/* Left List */}
      <div className="flex w-96 flex-col border-r border-slate-800 bg-slate-900/50">
        <div className="border-b border-slate-800 p-4">
          <div className="flex items-center gap-2">
            <Bot className="h-5 w-5 text-sky-400" />
            <h2 className="text-base font-semibold text-slate-100">Catalogue des Agents</h2>
          </div>
          <p className="mt-1 text-xs text-slate-400">
            Agents logiciels autonomes configurés pour l'orchestration
          </p>
          <div className="relative mt-3">
            <Search className="absolute left-2.5 top-2.5 h-3.5 w-3.5 text-slate-500" />
            <input
              type="text"
              placeholder="Filtrer les agents..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full rounded-lg border border-slate-800 bg-slate-950 py-1.5 pl-8 pr-3 text-xs text-slate-200 placeholder-slate-500 focus:border-sky-500 focus:outline-none"
            />
          </div>
        </div>

        <div className="flex-1 overflow-y-auto p-3 space-y-2">
          {filtered.map((agent) => {
            const isSelected = active?.id === agent.id
            return (
              <div
                key={agent.id}
                onClick={() => setSelectedAgent(agent)}
                className={`cursor-pointer rounded-xl border p-3 transition ${
                  isSelected
                    ? 'border-sky-500/60 bg-sky-950/20 shadow-sm shadow-sky-500/10'
                    : 'border-slate-800/80 bg-slate-900/80 hover:border-slate-700 hover:bg-slate-800/50'
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-sm text-slate-100">{agent.name}</span>
                  <span className="rounded bg-sky-500/10 px-2 py-0.5 font-mono text-[10px] text-sky-400 border border-sky-500/20">
                    {agent.llm_config.provider}
                  </span>
                </div>
                <p className="mt-1 text-xs text-slate-400">{agent.role}</p>
                <div className="mt-2.5 flex items-center gap-2 text-[11px] text-slate-500">
                  <span className="flex items-center gap-1 font-mono">
                    <Cpu className="h-3 w-3 text-slate-400" />
                    {agent.llm_config.model}
                  </span>
                  <span>•</span>
                  <span className="flex items-center gap-1">
                    <Sparkles className="h-3 w-3 text-violet-400" />
                    {agent.skills?.length || 0} skills
                  </span>
                </div>
              </div>
            )
          })}
        </div>
      </div>

      {/* Detail Pane */}
      <div className="flex-1 overflow-y-auto p-8">
        {active ? (
          <div className="max-w-3xl space-y-6">
            <div className="flex items-start justify-between border-b border-slate-800 pb-5">
              <div>
                <div className="flex items-center gap-3">
                  <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-sky-500/10 border border-sky-500/20 text-sky-400">
                    <Bot className="h-5 w-5" />
                  </div>
                  <div>
                    <h1 className="text-xl font-bold text-slate-100">{active.name}</h1>
                    <p className="text-xs font-mono text-slate-500">ID: {active.id}</p>
                  </div>
                </div>
                <p className="mt-2 text-sm text-slate-300 font-medium">{active.role}</p>
              </div>

              <div className="flex items-center gap-2">
                <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-500/30 bg-emerald-500/10 px-3 py-1 text-xs font-medium text-emerald-400">
                  <ShieldCheck className="h-3.5 w-3.5" />
                  Actif
                </span>
              </div>
            </div>

            {/* Model & Runtime Card */}
            <div className="grid grid-cols-2 gap-4">
              <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 space-y-2">
                <div className="flex items-center gap-2 text-xs font-semibold text-slate-300">
                  <Cpu className="h-4 w-4 text-sky-400" />
                  <span>Configuration LLM</span>
                </div>
                <div className="text-xs text-slate-400 space-y-1">
                  <div>
                    Fournisseur : <span className="font-mono text-slate-200">{active.llm_config.provider}</span>
                  </div>
                  <div>
                    Modèle : <span className="font-mono text-slate-200">{active.llm_config.model}</span>
                  </div>
                  <div>
                    Température : <span className="font-mono text-slate-200">{active.llm_config.temperature}</span>
                  </div>
                  <div>
                    Max Tokens : <span className="font-mono text-slate-200">{active.llm_config.max_tokens}</span>
                  </div>
                </div>
              </div>

              <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 space-y-2">
                <div className="flex items-center gap-2 text-xs font-semibold text-slate-300">
                  <Sparkles className="h-4 w-4 text-violet-400" />
                  <span>Compétences autorisées</span>
                </div>
                <div className="flex flex-wrap gap-1.5 pt-1">
                  {active.skills && active.skills.length > 0 ? (
                    active.skills.map((s) => (
                      <span
                        key={s}
                        className="rounded-md border border-violet-500/30 bg-violet-500/10 px-2 py-0.5 font-mono text-[11px] text-violet-300"
                      >
                        {s}
                      </span>
                    ))
                  ) : (
                    <span className="text-xs text-slate-500">Aucune compétence liée</span>
                  )}
                </div>
              </div>
            </div>

            {/* System Prompt */}
            <div>
              <div className="flex items-center gap-2 mb-2 text-xs font-semibold text-slate-300">
                <Terminal className="h-4 w-4 text-emerald-400" />
                <span>System Prompt & Instructions Opérationnelles</span>
              </div>
              <div className="rounded-xl border border-slate-800 bg-slate-900/90 p-4 font-mono text-xs leading-relaxed text-slate-300 whitespace-pre-wrap selection:bg-sky-500/30">
                {active.system_prompt}
              </div>
            </div>
          </div>
        ) : (
          <div className="flex h-full items-center justify-center text-sm text-slate-500">
            Aucun agent sélectionné
          </div>
        )}
      </div>
    </div>
  )
}
