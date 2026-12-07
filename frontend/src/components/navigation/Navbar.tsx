import React from 'react'
import {
  Workflow,
  Bot,
  Sparkles,
  Activity,
  Layers,
  CircleDot,
  Server,
} from 'lucide-react'
import { useFactoryStore } from '../../store/useFactoryStore'
import type { ViewMode } from '../../store/useFactoryStore'

export const Navbar: React.FC = () => {
  const activeView = useFactoryStore((state) => state.activeView)
  const setActiveView = useFactoryStore((state) => state.setActiveView)
  const activeRun = useFactoryStore((state) => state.activeRun)
  const activeWorkflow = useFactoryStore((state) => state.activeWorkflow)

  const navItems: { id: ViewMode; label: string; icon: React.ReactNode; badge?: string }[] = [
    {
      id: 'studio',
      label: 'Studio Visuel',
      icon: <Workflow className="h-4 w-4" />,
    },
    {
      id: 'agents',
      label: 'Agents',
      icon: <Bot className="h-4 w-4" />,
    },
    {
      id: 'skills',
      label: 'Skills Hermes',
      icon: <Sparkles className="h-4 w-4" />,
    },
    {
      id: 'mcp',
      label: 'MCP & Outils',
      icon: <Server className="h-4 w-4" />,
    },
    {
      id: 'runs',
      label: 'Runs & Télémétrie',
      icon: <Activity className="h-4 w-4" />,
      badge:
        activeRun?.status === 'waiting_approval'
          ? 'HITL'
          : activeRun?.status === 'running'
          ? 'Actif'
          : undefined,
    },
  ]

  return (
    <header className="flex h-14 w-full items-center justify-between border-b border-slate-800 bg-slate-900/90 px-5 backdrop-blur-md">
      {/* Brand */}
      <div className="flex items-center gap-3">
        <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-sky-500/10 border border-sky-500/20 text-sky-400">
          <Layers className="h-4 w-4" />
        </div>
        <div>
          <div className="flex items-center gap-2">
            <span className="font-bold tracking-tight text-slate-100 text-sm">
              Agentic Software Factory
            </span>
            <span className="rounded bg-sky-500/10 px-1.5 py-0.2 font-mono text-[9px] text-sky-400 border border-sky-500/30">
              STUDIO
            </span>
          </div>
          <p className="text-[10px] text-slate-400 leading-none">
            Orchestrateur visuel multi-agents & LangGraph
          </p>
        </div>
      </div>

      {/* Navigation Tabs */}
      <nav className="flex items-center gap-1 rounded-xl border border-slate-800 bg-slate-950/70 p-1">
        {navItems.map((item) => {
          const isActive = activeView === item.id
          return (
            <button
              key={item.id}
              onClick={() => setActiveView(item.id)}
              className={`flex items-center gap-2 rounded-lg px-3.5 py-1.5 text-xs font-medium transition ${
                isActive
                  ? 'bg-sky-500/20 text-sky-300 shadow-sm border border-sky-500/30'
                  : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/40'
              }`}
            >
              {item.icon}
              <span>{item.label}</span>
              {item.badge && (
                <span
                  className={`rounded-full px-1.5 py-0.2 text-[9px] font-bold ${
                    item.badge === 'HITL'
                      ? 'bg-amber-500/20 text-amber-300 border border-amber-500/40 animate-pulse'
                      : 'bg-sky-500/20 text-sky-300 border border-sky-500/40'
                  }`}
                >
                  {item.badge}
                </span>
              )}
            </button>
          )
        })}
      </nav>

      {/* Right Stats & Status */}
      <div className="flex items-center gap-4 text-xs">
        {activeWorkflow && (
          <div className="hidden sm:flex items-center gap-1.5 text-slate-400 border-r border-slate-800 pr-4">
            <span className="text-[11px] text-slate-500">Workflow :</span>
            <span className="font-semibold text-slate-200 truncate max-w-[140px]">
              {activeWorkflow.name}
            </span>
          </div>
        )}

        <div className="flex items-center gap-2">
          <div className="flex items-center gap-1.5 rounded-full border border-emerald-500/30 bg-emerald-500/10 px-2.5 py-1 text-[11px] text-emerald-400">
            <CircleDot className="h-3 w-3 animate-pulse" />
            <span className="font-medium">API Connectée</span>
          </div>
        </div>
      </div>
    </header>
  )
}
