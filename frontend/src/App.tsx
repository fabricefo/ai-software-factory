import React, { useEffect } from 'react'
import { Navbar } from './components/navigation/Navbar'
import { StudioView } from './views/StudioView'
import { AgentsView } from './views/AgentsView'
import { SkillsView } from './views/SkillsView'
import { RunsView } from './views/RunsView'
import { useFactoryStore } from './store/useFactoryStore'

export const App: React.FC = () => {
  const activeView = useFactoryStore((state) => state.activeView)
  const loadWorkflows = useFactoryStore((state) => state.loadWorkflows)
  const loadCatalogs = useFactoryStore((state) => state.loadCatalogs)
  const loadRuns = useFactoryStore((state) => state.loadRuns)

  useEffect(() => {
    // Initial fetch of catalogs and workflows
    loadWorkflows()
    loadCatalogs()
    loadRuns()
  }, [loadWorkflows, loadCatalogs, loadRuns])

  return (
    <div className="flex h-screen w-screen flex-col overflow-hidden bg-slate-950 font-sans text-slate-100 antialiased select-none">
      <Navbar />

      <main className="flex-1 overflow-hidden relative">
        {activeView === 'studio' && <StudioView />}
        {activeView === 'agents' && <AgentsView />}
        {activeView === 'skills' && <SkillsView />}
        {activeView === 'runs' && <RunsView />}
      </main>
    </div>
  )
}

export default App
