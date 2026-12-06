import React, { useState } from 'react'
import { Sparkles, Search, FileText, Tag, Folder } from 'lucide-react'
import { useFactoryStore } from '../store/useFactoryStore'
import type { SkillDefinition } from '../types'

export const SkillsView: React.FC = () => {
  const skills = useFactoryStore((state) => state.skills)
  const [search, setSearch] = useState('')
  const [selectedCategory, setSelectedCategory] = useState<string>('all')
  const [selectedSkill, setSelectedSkill] = useState<SkillDefinition | null>(
    skills[0] || null
  )

  const categories = [
    'all',
    ...Array.from(new Set(skills.map((s) => s.metadata?.category || 'général'))),
  ]

  const filtered = skills.filter((skill) => {
    const matchSearch =
      skill.name.toLowerCase().includes(search.toLowerCase()) ||
      (skill.metadata?.description || '').toLowerCase().includes(search.toLowerCase())
    const matchCat =
      selectedCategory === 'all' ||
      (skill.metadata?.category || 'général') === selectedCategory
    return matchSearch && matchCat
  })

  const active = selectedSkill || filtered[0] || null

  return (
    <div className="flex h-[calc(100vh-3.5rem)] w-full overflow-hidden bg-slate-950 text-slate-100">
      {/* Left List */}
      <div className="flex w-96 flex-col border-r border-slate-800 bg-slate-900/50">
        <div className="border-b border-slate-800 p-4 space-y-3">
          <div className="flex items-center gap-2">
            <Sparkles className="h-5 w-5 text-violet-400" />
            <h2 className="text-base font-semibold text-slate-100">Catalogue des Skills Hermes</h2>
          </div>
          <p className="text-xs text-slate-400">
            Compétences procédurales au standard SKILL.md
          </p>

          <div className="relative">
            <Search className="absolute left-2.5 top-2.5 h-3.5 w-3.5 text-slate-500" />
            <input
              type="text"
              placeholder="Rechercher une skill..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full rounded-lg border border-slate-800 bg-slate-950 py-1.5 pl-8 pr-3 text-xs text-slate-200 placeholder-slate-500 focus:border-violet-500 focus:outline-none"
            />
          </div>

          {/* Category Filter Pills */}
          <div className="flex flex-wrap gap-1.5">
            {categories.map((cat) => (
              <button
                key={cat}
                onClick={() => setSelectedCategory(cat)}
                className={`rounded-md px-2 py-0.5 text-[11px] font-medium capitalize transition ${
                  selectedCategory === cat
                    ? 'bg-violet-500/20 text-violet-300 border border-violet-500/40'
                    : 'bg-slate-800 text-slate-400 hover:text-slate-200'
                }`}
              >
                {cat}
              </button>
            ))}
          </div>
        </div>

        <div className="flex-1 overflow-y-auto p-3 space-y-2">
          {filtered.map((skill) => {
            const isSelected = active?.name === skill.name
            return (
              <div
                key={skill.name}
                onClick={() => setSelectedSkill(skill)}
                className={`cursor-pointer rounded-xl border p-3 transition ${
                  isSelected
                    ? 'border-violet-500/60 bg-violet-950/20 shadow-sm shadow-violet-500/10'
                    : 'border-slate-800/80 bg-slate-900/80 hover:border-slate-700 hover:bg-slate-800/50'
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-sm font-mono text-slate-100 truncate">
                    {skill.name}
                  </span>
                  <span className="rounded bg-violet-500/10 px-2 py-0.5 text-[10px] text-violet-400 border border-violet-500/20">
                    {skill.metadata?.category || 'general'}
                  </span>
                </div>
                <p className="mt-1 line-clamp-2 text-xs text-slate-400">
                  {skill.metadata?.description || 'Aucune description disponible.'}
                </p>
              </div>
            )
          })}
        </div>
      </div>

      {/* Detail Pane */}
      <div className="flex-1 overflow-y-auto p-8">
        {active ? (
          <div className="max-w-3xl space-y-6">
            <div className="border-b border-slate-800 pb-5">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-violet-500/10 border border-violet-500/20 text-violet-400">
                    <FileText className="h-5 w-5" />
                  </div>
                  <div>
                    <h1 className="text-xl font-bold font-mono text-slate-100">{active.name}</h1>
                    <p className="text-xs text-slate-500">Standard Hermes SKILL.md</p>
                  </div>
                </div>

                <span className="rounded-lg border border-slate-800 bg-slate-900 px-3 py-1 font-mono text-xs text-slate-300 flex items-center gap-1.5">
                  <Folder className="h-3.5 w-3.5 text-violet-400" />
                  {active.metadata?.category || 'général'}
                </span>
              </div>

              <p className="mt-3 text-sm text-slate-300">
                {active.metadata?.description || 'Pas de description'}
              </p>
            </div>

            {/* Frontmatter Metadata */}
            <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 space-y-2">
              <div className="flex items-center gap-2 text-xs font-semibold text-slate-300">
                <Tag className="h-3.5 w-3.5 text-violet-400" />
                <span>Métadonnées Frontmatter (YAML)</span>
              </div>
              <div className="grid grid-cols-2 gap-3 text-xs text-slate-400">
                <div>
                  Nom : <span className="font-mono text-slate-200">{active.metadata?.name || active.name}</span>
                </div>
                <div>
                  Catégorie : <span className="font-mono text-slate-200">{active.metadata?.category || 'n/a'}</span>
                </div>
              </div>
            </div>

            {/* Markdown Instructions / Content */}
            <div>
              <div className="flex items-center gap-2 mb-2 text-xs font-semibold text-slate-300">
                <FileText className="h-4 w-4 text-sky-400" />
                <span>Instructions procédurales (Corps Markdown)</span>
              </div>
              <div className="rounded-xl border border-slate-800 bg-slate-900/90 p-5 font-mono text-xs leading-relaxed text-slate-300 whitespace-pre-wrap selection:bg-violet-500/30">
                {active.instructions || '# Aucune instruction renseignée'}
              </div>
            </div>
          </div>
        ) : (
          <div className="flex h-full items-center justify-center text-sm text-slate-500">
            Aucune compétence sélectionnée
          </div>
        )}
      </div>
    </div>
  )
}
