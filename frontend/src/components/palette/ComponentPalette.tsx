import React, { useState } from 'react'
import {
  Bot,
  Play,
  CheckCircle2,
  GitBranch,
  UserCheck,
  Code2,
  Sparkles,
  Search,
  Layers,
  ChevronDown,
  ChevronRight,
  Info,
} from 'lucide-react'
import { useFactoryStore } from '../../store/useFactoryStore'

export const ComponentPalette: React.FC = () => {
  const agents = useFactoryStore((state) => state.agents)
  const skills = useFactoryStore((state) => state.skills)
  const [search, setSearch] = useState('')
  const [openSections, setOpenSections] = useState({
    controls: true,
    agents: true,
    skills: false,
  })

  const toggleSection = (section: keyof typeof openSections) => {
    setOpenSections((prev) => ({ ...prev, [section]: !prev[section] }))
  }

  const onDragStart = (
    event: React.DragEvent,
    nodeData: { type: string; label: string; agent_id?: string; config?: Record<string, any> }
  ) => {
    event.dataTransfer.setData('application/reactflow', JSON.stringify(nodeData))
    event.dataTransfer.effectAllowed = 'move'
  }

  const controlItems = [
    {
      type: 'start',
      label: 'Départ',
      desc: 'Point d\'entrée du workflow',
      icon: <Play className="h-4 w-4 fill-emerald-400 text-emerald-400" />,
      color: 'border-emerald-500/30 hover:border-emerald-500/60 bg-emerald-500/5',
    },
    {
      type: 'condition',
      label: 'Condition / Router',
      desc: 'Aiguillage selon expressions',
      icon: <GitBranch className="h-4 w-4 text-violet-400" />,
      color: 'border-violet-500/30 hover:border-violet-500/60 bg-violet-500/5',
      config: { expression: "status == 'approved'" },
    },
    {
      type: 'human_approval',
      label: 'Validation Humaine',
      desc: 'Pause HITL pour revue manuelle',
      icon: <UserCheck className="h-4 w-4 text-amber-400" />,
      color: 'border-amber-500/30 hover:border-amber-500/60 bg-amber-500/5',
      config: { prompt: "Veuillez valider les spécifications générées" },
    },
    {
      type: 'code_sandbox',
      label: 'Exécution Code',
      desc: 'Tests unitaires et sandbox',
      icon: <Code2 className="h-4 w-4 text-teal-400" />,
      color: 'border-teal-500/30 hover:border-teal-500/60 bg-teal-500/5',
    },
    {
      type: 'end',
      label: 'Fin',
      desc: 'Clôture du pipeline',
      icon: <CheckCircle2 className="h-4 w-4 text-rose-400" />,
      color: 'border-rose-500/30 hover:border-rose-500/60 bg-rose-500/5',
    },
  ]

  const filteredAgents = agents.filter(
    (a) =>
      a.name.toLowerCase().includes(search.toLowerCase()) ||
      a.role.toLowerCase().includes(search.toLowerCase()) ||
      a.skills.some((s) => s.toLowerCase().includes(search.toLowerCase()))
  )

  const filteredControls = controlItems.filter((c) =>
    c.label.toLowerCase().includes(search.toLowerCase()) ||
    c.desc.toLowerCase().includes(search.toLowerCase())
  )

  const filteredSkills = skills.filter((s) =>
    s.name.toLowerCase().includes(search.toLowerCase()) ||
    s.description.toLowerCase().includes(search.toLowerCase())
  )

  return (
    <aside className="flex h-full w-72 flex-col border-r border-slate-800 bg-slate-900/95 backdrop-blur select-none">
      {/* Header */}
      <div className="border-b border-slate-800 p-3.5">
        <div className="flex items-center gap-2 text-sm font-semibold text-slate-100">
          <Layers className="h-4 w-4 text-sky-400" />
          <span>Palette de composants</span>
        </div>
        <p className="mt-1 text-xs text-slate-400">
          Glissez-déposez des éléments sur le canvas
        </p>

        {/* Search */}
        <div className="relative mt-2.5">
          <Search className="absolute left-2.5 top-2.5 h-3.5 w-3.5 text-slate-500" />
          <input
            type="text"
            placeholder="Filtrer composants..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full rounded-lg border border-slate-700/80 bg-slate-950/80 py-1.5 pl-8 pr-3 text-xs text-slate-200 placeholder-slate-500 focus:border-sky-500 focus:outline-none focus:ring-1 focus:ring-sky-500"
          />
        </div>
      </div>

      {/* Accordions */}
      <div className="flex-1 overflow-y-auto p-3 space-y-4">
        {/* Nœuds de contrôle */}
        <div>
          <button
            onClick={() => toggleSection('controls')}
            className="flex w-full items-center justify-between py-1 text-xs font-semibold text-slate-300 hover:text-white"
          >
            <span className="flex items-center gap-1.5 uppercase tracking-wider text-[11px] text-slate-400">
              Contrôle & Flux ({filteredControls.length})
            </span>
            {openSections.controls ? (
              <ChevronDown className="h-3.5 w-3.5 text-slate-400" />
            ) : (
              <ChevronRight className="h-3.5 w-3.5 text-slate-400" />
            )}
          </button>

          {openSections.controls && (
            <div className="mt-2 space-y-2">
              {filteredControls.map((item) => (
                <div
                  key={item.type}
                  draggable
                  onDragStart={(e) =>
                    onDragStart(e, {
                      type: item.type,
                      label: item.label,
                      config: item.config,
                    })
                  }
                  className={`group flex cursor-grab items-center gap-3 rounded-xl border p-2.5 transition active:cursor-grabbing hover:shadow-md ${item.color}`}
                >
                  <div className="flex h-7 w-7 shrink-0 items-center justify-center rounded-lg bg-slate-900/80">
                    {item.icon}
                  </div>
                  <div className="min-w-0 flex-1">
                    <div className="text-xs font-medium text-slate-200 group-hover:text-white">
                      {item.label}
                    </div>
                    <div className="text-[10px] text-slate-400 truncate">
                      {item.desc}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Agents IA */}
        <div>
          <button
            onClick={() => toggleSection('agents')}
            className="flex w-full items-center justify-between py-1 text-xs font-semibold text-slate-300 hover:text-white"
          >
            <span className="flex items-center gap-1.5 uppercase tracking-wider text-[11px] text-sky-400/90">
              <Bot className="h-3.5 w-3.5" />
              Agents IA ({filteredAgents.length})
            </span>
            {openSections.agents ? (
              <ChevronDown className="h-3.5 w-3.5 text-slate-400" />
            ) : (
              <ChevronRight className="h-3.5 w-3.5 text-slate-400" />
            )}
          </button>

          {openSections.agents && (
            <div className="mt-2 space-y-2">
              {filteredAgents.length === 0 ? (
                <div className="rounded-lg border border-dashed border-slate-800 p-3 text-center text-xs text-slate-500">
                  Aucun agent trouvé
                </div>
              ) : (
                filteredAgents.map((agent) => (
                  <div
                    key={agent.id}
                    draggable
                    onDragStart={(e) =>
                      onDragStart(e, {
                        type: 'agent',
                        label: agent.name,
                        agent_id: agent.id,
                        config: {
                          role: agent.role,
                          system_prompt: agent.system_prompt,
                          llm: agent.llm_config,
                          skills: agent.skills,
                        },
                      })
                    }
                    className="group flex cursor-grab flex-col gap-1.5 rounded-xl border border-slate-800/80 bg-slate-950/40 p-2.5 transition active:cursor-grabbing hover:border-sky-500/50 hover:bg-sky-500/5 hover:shadow-md"
                  >
                    <div className="flex items-center gap-2">
                      <div className="flex h-6 w-6 items-center justify-center rounded-md bg-sky-500/20 text-sky-400">
                        <Bot className="h-3.5 w-3.5" />
                      </div>
                      <div className="min-w-0 flex-1">
                        <div className="text-xs font-semibold text-slate-200 group-hover:text-white truncate">
                          {agent.name}
                        </div>
                        <div className="text-[10px] text-sky-400/80 truncate">
                          {agent.role}
                        </div>
                      </div>
                    </div>

                    {agent.skills && agent.skills.length > 0 && (
                      <div className="flex flex-wrap gap-1 pt-1">
                        {agent.skills.slice(0, 3).map((skillName) => (
                          <span
                            key={skillName}
                            className="rounded bg-slate-800/80 px-1.5 py-0.5 text-[9px] text-slate-400 font-mono"
                          >
                            {skillName}
                          </span>
                        ))}
                        {agent.skills.length > 3 && (
                          <span className="text-[9px] text-slate-500">
                            +{agent.skills.length - 3}
                          </span>
                        )}
                      </div>
                    )}
                  </div>
                ))
              )}
            </div>
          )}
        </div>

        {/* Skills Catalog Quick View */}
        <div>
          <button
            onClick={() => toggleSection('skills')}
            className="flex w-full items-center justify-between py-1 text-xs font-semibold text-slate-300 hover:text-white"
          >
            <span className="flex items-center gap-1.5 uppercase tracking-wider text-[11px] text-violet-400/90">
              <Sparkles className="h-3.5 w-3.5" />
              Catalogue Skills ({filteredSkills.length})
            </span>
            {openSections.skills ? (
              <ChevronDown className="h-3.5 w-3.5 text-slate-400" />
            ) : (
              <ChevronRight className="h-3.5 w-3.5 text-slate-400" />
            )}
          </button>

          {openSections.skills && (
            <div className="mt-2 space-y-1.5">
              <div className="mb-2 flex items-center gap-1.5 rounded-lg bg-slate-950/60 p-2 text-[10px] text-slate-400">
                <Info className="h-3.5 w-3.5 text-sky-400 shrink-0" />
                <span>Les skills s'associent aux agents dans l'inspecteur à droite.</span>
              </div>
              {filteredSkills.map((skill) => (
                <div
                  key={skill.name}
                  className="rounded-lg border border-slate-800/70 bg-slate-950/30 p-2"
                >
                  <div className="flex items-center justify-between gap-1">
                    <span className="text-xs font-mono font-medium text-violet-300">
                      {skill.name}
                    </span>
                    <span className="rounded bg-slate-800 px-1 text-[9px] text-slate-400">
                      {skill.metadata?.category || 'skill'}
                    </span>
                  </div>
                  <div className="mt-1 text-[10px] text-slate-400 line-clamp-2">
                    {skill.description}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </aside>
  )
}
