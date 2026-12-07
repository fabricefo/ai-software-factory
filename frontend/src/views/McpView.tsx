import React, { useEffect, useState } from 'react'
import {
  Server,
  RefreshCw,
  Plus,
  Play,
  Trash2,
  CheckCircle2,
  XCircle,
  AlertCircle,
  Terminal,
  Radio,
  Clock,
  Code,
  Search,
  Sparkles,
} from 'lucide-react'
import { useFactoryStore } from '../store/useFactoryStore'
import type {
  MCPServerConfig,
  MCPToolDefinition,
  MCPServerTransport,
} from '../types'

export const McpView: React.FC = () => {
  const mcpServers = useFactoryStore((state) => state.mcpServers)
  const mcpTools = useFactoryStore((state) => state.mcpTools)
  const isLoadingMcp = useFactoryStore((state) => state.isLoadingMcp)
  const loadMcpServers = useFactoryStore((state) => state.loadMcpServers)
  const loadMcpTools = useFactoryStore((state) => state.loadMcpTools)
  const registerMcpServer = useFactoryStore((state) => state.registerMcpServer)
  const deleteMcpServer = useFactoryStore((state) => state.deleteMcpServer)
  const discoverMcpTools = useFactoryStore((state) => state.discoverMcpTools)
  const callMcpTool = useFactoryStore((state) => state.callMcpTool)

  const [selectedServerId, setSelectedServerId] = useState<string | null>(null)
  const [selectedTool, setSelectedTool] = useState<MCPToolDefinition | null>(null)
  const [activeTab, setActiveTab] = useState<'tools' | 'runner'>('tools')
  const [searchTool, setSearchTool] = useState('')

  // Add Server Modal State
  const [showAddModal, setShowAddModal] = useState(false)
  const [newServerId, setNewServerId] = useState('')
  const [newServerName, setNewServerName] = useState('')
  const [newServerDesc, setNewServerDesc] = useState('')
  const [newServerTransport, setNewServerTransport] = useState<MCPServerTransport>('stdio')
  const [newServerCommand, setNewServerCommand] = useState('python3')
  const [newServerArgs, setNewServerArgs] = useState('')
  const [newServerUrl, setNewServerUrl] = useState('http://localhost:8000/sse')

  // Tool Runner State
  const [runnerToolName, setRunnerToolName] = useState('')
  const [runnerServerId, setRunnerServerId] = useState('')
  const [runnerInputJson, setRunnerInputJson] = useState('{\n  \n}')
  const [runnerResult, setRunnerResult] = useState<any | null>(null)
  const [isRunningTool, setIsRunningTool] = useState(false)
  const [runnerError, setRunnerError] = useState<string | null>(null)

  useEffect(() => {
    loadMcpServers()
    loadMcpTools()
  }, [loadMcpServers, loadMcpTools])

  useEffect(() => {
    if (mcpServers.length > 0 && !selectedServerId) {
      setSelectedServerId(mcpServers[0].config.id)
    }
  }, [mcpServers, selectedServerId])

  const selectedServer = mcpServers.find((s) => s.config.id === selectedServerId) || null

  const filteredTools = mcpTools.filter((t) => {
    const matchServer = !selectedServerId || t.server_id === selectedServerId
    const matchSearch =
      t.name.toLowerCase().includes(searchTool.toLowerCase()) ||
      t.description.toLowerCase().includes(searchTool.toLowerCase())
    return matchServer && matchSearch
  })

  const handleRegisterServer = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!newServerId.trim() || !newServerName.trim()) return

    const cfg: MCPServerConfig = {
      id: newServerId.trim(),
      name: newServerName.trim(),
      description: newServerDesc.trim() || undefined,
      transport: newServerTransport,
      command: newServerTransport === 'stdio' ? newServerCommand.trim() : undefined,
      args:
        newServerTransport === 'stdio' && newServerArgs.trim()
          ? newServerArgs.split(' ').filter(Boolean)
          : undefined,
      url: newServerTransport !== 'stdio' ? newServerUrl.trim() : undefined,
      enabled: true,
    }

    try {
      await registerMcpServer(cfg)
      setShowAddModal(false)
      setNewServerId('')
      setNewServerName('')
      setNewServerDesc('')
      setSelectedServerId(cfg.id)
    } catch (err: any) {
      alert(`Erreur d'enregistrement : ${err.message || err}`)
    }
  }

  const handleRunTool = async () => {
    if (!runnerToolName) return
    setIsRunningTool(true)
    setRunnerError(null)
    setRunnerResult(null)

    let parsedArgs = {}
    try {
      parsedArgs = JSON.parse(runnerInputJson)
    } catch (err: any) {
      setIsRunningTool(false)
      setRunnerError(`Format JSON invalide : ${err.message}`)
      return
    }

    try {
      const res = await callMcpTool({
        server_id: runnerServerId || undefined,
        tool_name: runnerToolName,
        arguments: parsedArgs,
      })

      if (!res.success) {
        setRunnerError(res.error || 'Erreur inconnue lors de l’appel du tool.')
      }
      setRunnerResult(res)
    } catch (err: any) {
      setRunnerError(err.message || String(err))
    } finally {
      setIsRunningTool(false)
    }
  }

  const openToolInRunner = (tool: MCPToolDefinition) => {
    setRunnerToolName(tool.name)
    setRunnerServerId(tool.server_id)
    setSelectedTool(tool)

    // Pre-fill skeleton parameters from input schema
    const skeleton: Record<string, any> = {}
    if (tool.input_schema?.properties) {
      Object.entries(tool.input_schema.properties).forEach(([k, prop]: [string, any]) => {
        skeleton[k] = prop.type === 'string' ? '' : prop.type === 'number' ? 0 : {}
      })
    }
    setRunnerInputJson(JSON.stringify(skeleton, null, 2))
    setActiveTab('runner')
  }

  return (
    <div className="flex h-[calc(100vh-3.5rem)] w-full overflow-hidden bg-slate-950 text-slate-100">
      {/* LEFT COLUMN: Servers List & Manager */}
      <div className="flex w-80 flex-col border-r border-slate-800 bg-slate-900/60 backdrop-blur-md">
        <div className="border-b border-slate-800 p-4 space-y-3">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <div className="flex h-7 w-7 items-center justify-center rounded-lg bg-sky-500/10 border border-sky-500/20 text-sky-400">
                <Server className="h-4 w-4" />
              </div>
              <h2 className="text-sm font-semibold text-slate-100">Serveurs MCP</h2>
            </div>
            <button
              onClick={() => setShowAddModal(true)}
              className="flex items-center gap-1 rounded-md bg-sky-600 hover:bg-sky-500 px-2.5 py-1 text-xs font-medium text-white transition shadow-sm"
              title="Ajouter un serveur"
            >
              <Plus className="h-3.5 w-3.5" />
              <span>Nouveau</span>
            </button>
          </div>
          <p className="text-[11px] text-slate-400">
            Intégration d'outils externes selon le standard Model Context Protocol.
          </p>
        </div>

        {/* Server Cards */}
        <div className="flex-1 overflow-y-auto p-3 space-y-2">
          {mcpServers.length === 0 ? (
            <div className="rounded-lg border border-dashed border-slate-800 p-6 text-center text-xs text-slate-500">
              Aucun serveur MCP configuré. Cliquez sur "Nouveau" pour en ajouter un.
            </div>
          ) : (
            mcpServers.map((srv) => {
              const isSelected = selectedServerId === srv.config.id
              const isConnected = srv.status === 'connected'
              return (
                <div
                  key={srv.config.id}
                  onClick={() => setSelectedServerId(srv.config.id)}
                  className={`group relative cursor-pointer rounded-lg border p-3 transition ${
                    isSelected
                      ? 'border-sky-500/60 bg-sky-950/20 shadow-md shadow-sky-950/30'
                      : 'border-slate-800/80 bg-slate-900/40 hover:border-slate-700'
                  }`}
                >
                  <div className="flex items-start justify-between">
                    <div className="flex items-center gap-2">
                      {srv.config.transport === 'stdio' ? (
                        <Terminal className="h-3.5 w-3.5 text-slate-400" />
                      ) : (
                        <Radio className="h-3.5 w-3.5 text-amber-400" />
                      )}
                      <span className="font-semibold text-xs text-slate-200">
                        {srv.config.name}
                      </span>
                    </div>

                    {/* Status Dot */}
                    <div className="flex items-center gap-1">
                      <span
                        className={`inline-block h-2 w-2 rounded-full ${
                          isConnected
                            ? 'bg-emerald-400 shadow-[0_0_8px_rgba(52,211,153,0.6)] animate-pulse'
                            : srv.status === 'error'
                            ? 'bg-rose-400'
                            : 'bg-slate-600'
                        }`}
                      />
                      <span className="text-[10px] uppercase font-mono tracking-wider text-slate-400">
                        {srv.status}
                      </span>
                    </div>
                  </div>

                  <div className="mt-2 text-[11px] text-slate-400 line-clamp-2">
                    {srv.config.description || 'Aucune description'}
                  </div>

                  {/* Badges & Actions */}
                  <div className="mt-3 flex items-center justify-between border-t border-slate-800/60 pt-2 text-[10px] text-slate-500 font-mono">
                    <span className="rounded bg-slate-800/80 px-1.5 py-0.5 text-slate-300">
                      {srv.tools.length} outils
                    </span>

                    <div className="flex items-center gap-1">
                      <button
                        onClick={(e) => {
                          e.stopPropagation()
                          discoverMcpTools(srv.config.id)
                        }}
                        disabled={isLoadingMcp}
                        title="Découvrir les outils"
                        className="rounded p-1 hover:bg-slate-800 text-slate-400 hover:text-sky-300 transition"
                      >
                        <RefreshCw className={`h-3 w-3 ${isLoadingMcp ? 'animate-spin' : ''}`} />
                      </button>
                      <button
                        onClick={(e) => {
                          e.stopPropagation()
                          if (confirm(`Supprimer le serveur MCP "${srv.config.name}" ?`)) {
                            deleteMcpServer(srv.config.id)
                          }
                        }}
                        title="Supprimer le serveur"
                        className="rounded p-1 hover:bg-rose-950/40 text-slate-400 hover:text-rose-400 transition"
                      >
                        <Trash2 className="h-3 w-3" />
                      </button>
                    </div>
                  </div>
                </div>
              )
            })
          )}
        </div>
      </div>

      {/* RIGHT MAIN WORKSPACE */}
      <div className="flex flex-1 flex-col overflow-hidden bg-slate-950">
        {/* Workspace Top Toolbar */}
        <div className="flex h-12 items-center justify-between border-b border-slate-800 bg-slate-900/40 px-6">
          <div className="flex items-center gap-4">
            <button
              onClick={() => setActiveTab('tools')}
              className={`flex items-center gap-2 border-b-2 py-3 text-xs font-medium transition ${
                activeTab === 'tools'
                  ? 'border-sky-400 text-sky-400'
                  : 'border-transparent text-slate-400 hover:text-slate-200'
              }`}
            >
              <Code className="h-3.5 w-3.5" />
              <span>
                Catalogue des Outils ({filteredTools.length})
                {selectedServer && (
                  <span className="ml-2 font-mono text-[10px] text-sky-400/80 bg-sky-950/40 px-1.5 py-0.5 rounded border border-sky-800/40">
                    {selectedServer.config.name}
                  </span>
                )}
              </span>
            </button>
            <button
              onClick={() => setActiveTab('runner')}
              className={`flex items-center gap-2 border-b-2 py-3 text-xs font-medium transition ${
                activeTab === 'runner'
                  ? 'border-sky-400 text-sky-400'
                  : 'border-transparent text-slate-400 hover:text-slate-200'
              }`}
            >
              <Play className="h-3.5 w-3.5" />
              <span>Test Runner Interactif</span>
            </button>
          </div>

          {activeTab === 'tools' && (
            <div className="relative w-64">
              <Search className="absolute left-2.5 top-2.5 h-3.5 w-3.5 text-slate-500" />
              <input
                type="text"
                placeholder="Rechercher un outil MCP..."
                value={searchTool}
                onChange={(e) => setSearchTool(e.target.value)}
                className="w-full rounded-md border border-slate-800 bg-slate-900/80 py-1 pl-8 pr-3 text-xs text-slate-200 placeholder-slate-500 focus:border-sky-500 focus:outline-none"
              />
            </div>
          )}
        </div>

        {/* TAB 1: TOOLS CATALOG */}
        {activeTab === 'tools' && (
          <div className="flex-1 overflow-y-auto p-6">
            {filteredTools.length === 0 ? (
              <div className="flex flex-col items-center justify-center p-12 text-center text-slate-500">
                <Sparkles className="h-8 w-8 text-slate-600 mb-2" />
                <p className="text-sm font-medium text-slate-400">Aucun outil trouvé</p>
                <p className="text-xs text-slate-500 max-w-sm mt-1">
                  Assurez-vous que le serveur MCP sélectionné est connecté et que vous avez cliqué sur
                  "Découvrir les outils".
                </p>
              </div>
            ) : (
              <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
                {filteredTools.map((tool) => (
                  <div
                    key={tool.name}
                    className="flex flex-col justify-between rounded-xl border border-slate-800/80 bg-slate-900/50 p-4 shadow-sm hover:border-slate-700 transition"
                  >
                    <div>
                      <div className="flex items-start justify-between gap-2">
                        <div>
                          <h3 className="font-mono text-sm font-semibold text-sky-300">
                            {tool.original_name}
                          </h3>
                          <span className="text-[10px] font-mono text-slate-500">
                            ID: {tool.name}
                          </span>
                        </div>
                        <span className="rounded bg-sky-500/10 px-2 py-0.5 font-mono text-[10px] text-sky-400 border border-sky-500/30">
                          {tool.server_id}
                        </span>
                      </div>

                      <p className="mt-2 text-xs text-slate-300 leading-relaxed">
                        {tool.description || 'Aucune description fournie.'}
                      </p>

                      {/* Schema summary */}
                      <div className="mt-3 rounded-lg border border-slate-800 bg-slate-950 p-2.5">
                        <span className="text-[10px] font-mono uppercase tracking-wider text-slate-500">
                          Paramètres acceptés (JSON Schema) :
                        </span>
                        <pre className="mt-1 max-h-32 overflow-x-auto text-[11px] font-mono text-slate-400">
                          {JSON.stringify(tool.input_schema, null, 2)}
                        </pre>
                      </div>
                    </div>

                    <div className="mt-4 flex items-center justify-end pt-2 border-t border-slate-800/60">
                      <button
                        onClick={() => openToolInRunner(tool)}
                        className="flex items-center gap-1.5 rounded-md bg-sky-500/10 hover:bg-sky-500/20 border border-sky-500/30 px-3 py-1 text-xs font-medium text-sky-300 transition"
                      >
                        <Play className="h-3 w-3" />
                        <span>Tester l'outil</span>
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* TAB 2: INTERACTIVE TEST RUNNER */}
        {activeTab === 'runner' && (
          <div className="flex flex-1 overflow-hidden p-6 gap-6">
            {/* Input Config */}
            <div className="flex w-1/2 flex-col rounded-xl border border-slate-800 bg-slate-900/40 p-4">
              <h3 className="text-xs font-semibold text-slate-200 uppercase tracking-wider mb-3 flex items-center gap-2">
                <Code className="h-4 w-4 text-sky-400" />
                Paramètres d'appel MCP
              </h3>

              <div className="space-y-3 flex-1 flex flex-col">
                <div>
                  <div className="flex items-center justify-between">
                    <label className="text-[11px] font-medium text-slate-400">Outil à exécuter</label>
                    {selectedTool && (
                      <span className="text-[10px] font-mono text-sky-400">
                        {selectedTool.server_id}
                      </span>
                    )}
                  </div>
                  <select
                    value={runnerToolName}
                    onChange={(e) => {
                      const tName = e.target.value
                      setRunnerToolName(tName)
                      const t = mcpTools.find((x) => x.name === tName || x.original_name === tName)
                      if (t) {
                        setRunnerServerId(t.server_id)
                        setSelectedTool(t)
                      } else {
                        setSelectedTool(null)
                      }
                    }}
                    className="mt-1 w-full rounded-md border border-slate-800 bg-slate-950 px-3 py-1.5 text-xs text-slate-200 focus:border-sky-500 focus:outline-none"
                  >
                    <option value="">-- Choisir un outil --</option>
                    {mcpTools.map((t) => (
                      <option key={t.name} value={t.name}>
                        {t.server_id} : {t.original_name}
                      </option>
                    ))}
                  </select>
                  {selectedTool?.description && (
                    <p className="mt-1.5 text-[11px] text-slate-400 line-clamp-2">
                      {selectedTool.description}
                    </p>
                  )}
                </div>

                <div className="flex-1 flex flex-col">
                  <div className="flex items-center justify-between mb-1">
                    <label className="text-[11px] font-medium text-slate-400">
                      Arguments d'entrée (JSON)
                    </label>
                    <button
                      onClick={() => {
                        try {
                          const formatted = JSON.stringify(JSON.parse(runnerInputJson), null, 2)
                          setRunnerInputJson(formatted)
                        } catch {}
                      }}
                      className="text-[10px] text-sky-400 hover:underline"
                    >
                      Formater
                    </button>
                  </div>
                  <textarea
                    value={runnerInputJson}
                    onChange={(e) => setRunnerInputJson(e.target.value)}
                    className="flex-1 font-mono text-xs rounded-md border border-slate-800 bg-slate-950 p-3 text-slate-200 focus:border-sky-500 focus:outline-none resize-none"
                    placeholder="{\n  &quot;key&quot;: &quot;value&quot;\n}"
                  />
                </div>

                <button
                  onClick={handleRunTool}
                  disabled={isRunningTool || !runnerToolName}
                  className="w-full flex items-center justify-center gap-2 rounded-md bg-sky-600 hover:bg-sky-500 disabled:opacity-50 px-4 py-2 text-xs font-semibold text-white transition shadow-md shadow-sky-950/40"
                >
                  <Play className={`h-3.5 w-3.5 ${isRunningTool ? 'animate-spin' : ''}`} />
                  <span>{isRunningTool ? 'Exécution en cours...' : 'Exécuter l’outil MCP'}</span>
                </button>
              </div>
            </div>

            {/* Execution Result */}
            <div className="flex w-1/2 flex-col rounded-xl border border-slate-800 bg-slate-900/40 p-4">
              <div className="flex items-center justify-between mb-3">
                <h3 className="text-xs font-semibold text-slate-200 uppercase tracking-wider flex items-center gap-2">
                  <Terminal className="h-4 w-4 text-emerald-400" />
                  Résultat de l'exécution
                </h3>

                {runnerResult && (
                  <div className="flex items-center gap-2">
                    <span
                      className={`flex items-center gap-1 rounded-md px-2 py-0.5 text-[10px] font-medium ${
                        runnerResult.success
                          ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
                          : 'bg-rose-500/10 text-rose-400 border border-rose-500/20'
                      }`}
                    >
                      {runnerResult.success ? (
                        <CheckCircle2 className="h-3 w-3" />
                      ) : (
                        <XCircle className="h-3 w-3" />
                      )}
                      <span>{runnerResult.success ? 'Succès' : 'Échec'}</span>
                    </span>
                    <span className="flex items-center gap-1 text-[10px] font-mono text-slate-500">
                      <Clock className="h-3 w-3" />
                      {runnerResult.execution_time_ms.toFixed(1)} ms
                    </span>
                  </div>
                )}
              </div>

              <div className="flex-1 rounded-md border border-slate-800 bg-slate-950 p-4 overflow-y-auto">
                {runnerError ? (
                  <div className="rounded-md border border-rose-900/50 bg-rose-950/30 p-3 text-xs text-rose-300">
                    <div className="font-semibold flex items-center gap-1.5 mb-1">
                      <AlertCircle className="h-3.5 w-3.5" />
                      Erreur d'exécution
                    </div>
                    <pre className="font-mono whitespace-pre-wrap">{runnerError}</pre>
                  </div>
                ) : runnerResult ? (
                  <pre className="font-mono text-xs text-emerald-300 whitespace-pre-wrap">
                    {JSON.stringify(runnerResult.result, null, 2)}
                  </pre>
                ) : (
                  <div className="h-full flex flex-col items-center justify-center text-center text-slate-600 text-xs">
                    <Terminal className="h-8 w-8 mb-2 opacity-50" />
                    <span>Sélectionnez un outil et lancez l'appel pour voir le résultat.</span>
                  </div>
                )}
              </div>
            </div>
          </div>
        )}
      </div>

      {/* MODAL: ADD MCP SERVER */}
      {showAddModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 backdrop-blur-sm p-4">
          <div className="w-full max-w-lg rounded-xl border border-slate-800 bg-slate-900 p-6 shadow-2xl space-y-4">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <h3 className="text-sm font-semibold text-slate-100 flex items-center gap-2">
                <Server className="h-4 w-4 text-sky-400" />
                Déclarer un serveur MCP
              </h3>
              <button
                onClick={() => setShowAddModal(false)}
                className="text-slate-400 hover:text-slate-200 text-xs"
              >
                ✕
              </button>
            </div>

            <form onSubmit={handleRegisterServer} className="space-y-3">
              <div>
                <label className="text-[11px] font-medium text-slate-300">Identifiant unique (ID)</label>
                <input
                  type="text"
                  required
                  placeholder="ex: filesystem, github-tools"
                  value={newServerId}
                  onChange={(e) => setNewServerId(e.target.value)}
                  className="mt-1 w-full rounded-md border border-slate-800 bg-slate-950 px-3 py-1.5 text-xs text-slate-200 focus:border-sky-500 focus:outline-none"
                />
              </div>

              <div>
                <label className="text-[11px] font-medium text-slate-300">Nom lisible</label>
                <input
                  type="text"
                  required
                  placeholder="ex: GitHub MCP Server"
                  value={newServerName}
                  onChange={(e) => setNewServerName(e.target.value)}
                  className="mt-1 w-full rounded-md border border-slate-800 bg-slate-950 px-3 py-1.5 text-xs text-slate-200 focus:border-sky-500 focus:outline-none"
                />
              </div>

              <div>
                <label className="text-[11px] font-medium text-slate-300">Description</label>
                <input
                  type="text"
                  placeholder="Utilité et contexte de ce serveur"
                  value={newServerDesc}
                  onChange={(e) => setNewServerDesc(e.target.value)}
                  className="mt-1 w-full rounded-md border border-slate-800 bg-slate-950 px-3 py-1.5 text-xs text-slate-200 focus:border-sky-500 focus:outline-none"
                />
              </div>

              <div>
                <label className="text-[11px] font-medium text-slate-300">Type de transport</label>
                <div className="mt-1 flex gap-4">
                  <label className="flex items-center gap-1.5 text-xs text-slate-300 cursor-pointer">
                    <input
                      type="radio"
                      name="transport"
                      value="stdio"
                      checked={newServerTransport === 'stdio'}
                      onChange={() => setNewServerTransport('stdio')}
                      className="text-sky-500"
                    />
                    <span>stdio (processus local / CLI)</span>
                  </label>
                  <label className="flex items-center gap-1.5 text-xs text-slate-300 cursor-pointer">
                    <input
                      type="radio"
                      name="transport"
                      value="sse"
                      checked={newServerTransport === 'sse'}
                      onChange={() => setNewServerTransport('sse')}
                      className="text-sky-500"
                    />
                    <span>sse (HTTP / Server-Sent Events)</span>
                  </label>
                </div>
              </div>

              {newServerTransport === 'stdio' ? (
                <>
                  <div>
                    <label className="text-[11px] font-medium text-slate-300">Commande</label>
                    <input
                      type="text"
                      placeholder="ex: npx, python3, /usr/bin/docker"
                      value={newServerCommand}
                      onChange={(e) => setNewServerCommand(e.target.value)}
                      className="mt-1 w-full rounded-md border border-slate-800 bg-slate-950 px-3 py-1.5 text-xs text-slate-200 focus:border-sky-500 focus:outline-none"
                    />
                  </div>
                  <div>
                    <label className="text-[11px] font-medium text-slate-300">
                      Arguments (séparés par un espace)
                    </label>
                    <input
                      type="text"
                      placeholder="ex: -y @modelcontextprotocol/server-filesystem /tmp"
                      value={newServerArgs}
                      onChange={(e) => setNewServerArgs(e.target.value)}
                      className="mt-1 w-full rounded-md border border-slate-800 bg-slate-950 px-3 py-1.5 text-xs text-slate-200 focus:border-sky-500 focus:outline-none"
                    />
                  </div>
                </>
              ) : (
                <div>
                  <label className="text-[11px] font-medium text-slate-300">URL SSE</label>
                  <input
                    type="url"
                    placeholder="http://localhost:8000/sse"
                    value={newServerUrl}
                    onChange={(e) => setNewServerUrl(e.target.value)}
                    className="mt-1 w-full rounded-md border border-slate-800 bg-slate-950 px-3 py-1.5 text-xs text-slate-200 focus:border-sky-500 focus:outline-none"
                  />
                </div>
              )}

              <div className="mt-6 flex justify-end gap-2 border-t border-slate-800 pt-4">
                <button
                  type="button"
                  onClick={() => setShowAddModal(false)}
                  className="rounded-md border border-slate-800 bg-slate-950 px-3 py-1.5 text-xs font-medium text-slate-400 hover:text-slate-200 transition"
                >
                  Annuler
                </button>
                <button
                  type="submit"
                  className="rounded-md bg-sky-600 hover:bg-sky-500 px-3 py-1.5 text-xs font-medium text-white transition shadow-sm"
                >
                  Enregistrer
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}
