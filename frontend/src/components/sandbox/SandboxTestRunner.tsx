import React, { useState, useEffect } from 'react'
import {
  Play,
  CheckCircle2,
  XCircle,
  AlertTriangle,
  Clock,
  Cpu,
  Layers,
  ShieldCheck,
  ShieldAlert,
  Loader2,
  RefreshCw,
  ChevronDown,
  ChevronRight,
  Sliders,
} from 'lucide-react'
import { api } from '../../services/api'
import type {
  DockerDaemonStatus,
  SandboxExecutionRequest,
  SandboxExecutionResult,
  TestFramework,
} from '../../types'

interface SandboxTestRunnerProps {
  runId?: string
  nodeId?: string
  initialRepoPath?: string
}

export const SandboxTestRunner: React.FC<SandboxTestRunnerProps> = ({
  runId,
  nodeId,
  initialRepoPath = '.',
}) => {
  const [dockerStatus, setDockerStatus] = useState<DockerDaemonStatus | null>(null)
  const [isLoadingStatus, setIsLoadingStatus] = useState(false)
  const [isRunning, setIsRunning] = useState(false)
  const [result, setResult] = useState<SandboxExecutionResult | null>(null)
  const [error, setError] = useState<string | null>(null)

  // Execution parameters
  const [framework, setFramework] = useState<TestFramework>('pytest')
  const [repoPath, setRepoPath] = useState(initialRepoPath)
  const [testFiles, setTestFiles] = useState('')
  const [testCommand, setTestCommand] = useState('')
  const [timeoutSeconds, setTimeoutSeconds] = useState(60)
  const [memoryLimit, setMemoryLimit] = useState('512m')
  const [cpuLimit, setCpuLimit] = useState(1.0)
  const [networkDisabled, setNetworkDisabled] = useState(true)
  const [useDocker, setUseDocker] = useState(true)
  const [createArtifact, setCreateArtifact] = useState(true)

  // UI state
  const [showConfig, setShowConfig] = useState(false)
  const [expandedTracebacks, setExpandedTracebacks] = useState<Record<number, boolean>>({})
  const [activeConsoleTab, setActiveConsoleTab] = useState<'cases' | 'stdout' | 'stderr'>('cases')

  const fetchStatus = async () => {
    setIsLoadingStatus(true)
    setError(null)
    try {
      const status = await api.getSandboxStatus()
      setDockerStatus(status)
    } catch (err: any) {
      setError(err.message || 'Impossible de vérifier le daemon Docker')
    } finally {
      setIsLoadingStatus(false)
    }
  }

  useEffect(() => {
    fetchStatus()
  }, [])

  const handleRun = async () => {
    setIsRunning(true)
    setError(null)
    try {
      const filesList = testFiles.trim()
        ? testFiles.split(',').map((f) => f.trim()).filter(Boolean)
        : null

      const request: SandboxExecutionRequest = {
        framework,
        repo_path: repoPath || '.',
        test_files: filesList,
        test_command: testCommand.trim() || null,
        timeout_seconds: timeoutSeconds,
        memory_limit: memoryLimit,
        cpu_limit: cpuLimit,
        network_disabled: networkDisabled,
        use_docker: useDocker,
        create_artifact: createArtifact,
        run_id: runId || null,
        node_id: nodeId || null,
      }

      const res = await api.runSandbox(request)
      setResult(res)
      if (res.failed_count > 0 || res.error_count > 0) {
        setActiveConsoleTab('cases')
      }
    } catch (err: any) {
      setError(err.message || "Échec de l'exécution de la sandbox")
    } finally {
      setIsRunning(false)
    }
  }

  const toggleTraceback = (idx: number) => {
    setExpandedTracebacks((prev) => ({ ...prev, [idx]: !prev[idx] }))
  }

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-xl text-slate-200">
      {/* Header bar */}
      <div className="px-6 py-4 bg-slate-950/80 border-b border-slate-800 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="p-2 bg-indigo-500/10 text-indigo-400 rounded-lg">
            <Layers className="w-5 h-5" />
          </div>
          <div>
            <h3 className="text-base font-semibold text-slate-100 flex items-center gap-2">
              Sandbox Test Runner
              <span className="text-xs px-2 py-0.5 rounded-full bg-slate-800 text-slate-400 font-mono">
                T3.4
              </span>
            </h3>
            <p className="text-xs text-slate-400">
              Exécution hermétique de suites de tests en conteneur Docker avec quotas et parsing
            </p>
          </div>
        </div>

        {/* Docker Daemon Status Badge */}
        <div className="flex items-center gap-3">
          {isLoadingStatus ? (
            <div className="flex items-center gap-2 text-xs text-slate-400">
              <Loader2 className="w-3.5 h-3.5 animate-spin" />
              Vérification Docker...
            </div>
          ) : dockerStatus?.available ? (
            <div className="flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-medium bg-emerald-950/60 border border-emerald-800/80 text-emerald-300">
              <ShieldCheck className="w-3.5 h-3.5 text-emerald-400" />
              <span>Docker {dockerStatus.version || 'Actif'}</span>
            </div>
          ) : (
            <div className="flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-medium bg-amber-950/60 border border-amber-800/80 text-amber-300">
              <ShieldAlert className="w-3.5 h-3.5 text-amber-400" />
              <span>Daemon Inactif (Fallback Subprocess)</span>
            </div>
          )}

          <button
            onClick={fetchStatus}
            disabled={isLoadingStatus}
            className="p-1.5 text-slate-400 hover:text-slate-200 hover:bg-slate-800 rounded-lg transition"
            title="Rafraîchir statut Docker"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${isLoadingStatus ? 'animate-spin' : ''}`} />
          </button>
        </div>
      </div>

      {/* Main control area */}
      <div className="p-6 space-y-4">
        {/* Form Grid */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div>
            <label className="block text-xs font-medium text-slate-400 mb-1">
              Framework de test
            </label>
            <select
              value={framework}
              onChange={(e) => setFramework(e.target.value as TestFramework)}
              className="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-indigo-500"
            >
              <option value="pytest">Pytest (Python)</option>
              <option value="npm_test">npm test (Node.js)</option>
              <option value="jest">Jest (React / Node)</option>
              <option value="vitest">Vitest (Vite / React)</option>
              <option value="custom">Commande personnalisée</option>
            </select>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-400 mb-1">
              Répertoire de travail
            </label>
            <input
              type="text"
              value={repoPath}
              onChange={(e) => setRepoPath(e.target.value)}
              placeholder="ex: . ou /workspace"
              className="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-indigo-500 font-mono"
            />
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-400 mb-1">
              Fichiers ciblés (optionnel)
            </label>
            <input
              type="text"
              value={testFiles}
              onChange={(e) => setTestFiles(e.target.value)}
              placeholder="tests/test_auth.py, tests/test_api.py"
              className="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-indigo-500 font-mono"
            />
          </div>

          <div className="flex items-end gap-2">
            <button
              onClick={() => setShowConfig(!showConfig)}
              className={`px-3 py-2 border rounded-lg text-sm flex items-center gap-1.5 transition ${
                showConfig
                  ? 'bg-slate-800 border-indigo-500 text-indigo-300'
                  : 'bg-slate-800/80 border-slate-700 text-slate-300 hover:bg-slate-700'
              }`}
            >
              <Sliders className="w-4 h-4" />
              <span>Quotas</span>
            </button>

            <button
              onClick={handleRun}
              disabled={isRunning}
              className="flex-1 bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white font-medium px-4 py-2 rounded-lg text-sm flex items-center justify-center gap-2 shadow-lg shadow-indigo-600/20 transition"
            >
              {isRunning ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  <span>Exécution...</span>
                </>
              ) : (
                <>
                  <Play className="w-4 h-4 fill-white" />
                  <span>Lancer tests</span>
                </>
              )}
            </button>
          </div>
        </div>

        {/* Custom command field when framework is 'custom' */}
        {framework === 'custom' && (
          <div>
            <label className="block text-xs font-medium text-slate-400 mb-1">
              Commande de test personnalisée
            </label>
            <input
              type="text"
              value={testCommand}
              onChange={(e) => setTestCommand(e.target.value)}
              placeholder="ex: pytest tests/test_core.py -v -m 'not slow'"
              className="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-indigo-500 font-mono"
            />
          </div>
        )}

        {/* Collapsible Sandbox Quota & Isolation Settings */}
        {showConfig && (
          <div className="p-4 bg-slate-950/60 border border-slate-800 rounded-lg grid grid-cols-2 md:grid-cols-4 gap-4 text-xs">
            <div>
              <label className="block text-slate-400 mb-1 flex items-center gap-1">
                <Clock className="w-3.5 h-3.5 text-slate-500" /> Timeout (secondes)
              </label>
              <input
                type="number"
                value={timeoutSeconds}
                onChange={(e) => setTimeoutSeconds(Number(e.target.value))}
                min={5}
                max={300}
                className="w-full bg-slate-800 border border-slate-700 rounded px-2.5 py-1.5 text-slate-200"
              />
            </div>

            <div>
              <label className="block text-slate-400 mb-1 flex items-center gap-1">
                <Cpu className="w-3.5 h-3.5 text-slate-500" /> Quota CPU
              </label>
              <input
                type="number"
                step="0.5"
                value={cpuLimit}
                onChange={(e) => setCpuLimit(Number(e.target.value))}
                min={0.5}
                max={4.0}
                className="w-full bg-slate-800 border border-slate-700 rounded px-2.5 py-1.5 text-slate-200"
              />
            </div>

            <div>
              <label className="block text-slate-400 mb-1">Quota Mémoire RAM</label>
              <select
                value={memoryLimit}
                onChange={(e) => setMemoryLimit(e.target.value)}
                className="w-full bg-slate-800 border border-slate-700 rounded px-2.5 py-1.5 text-slate-200"
              >
                <option value="256m">256 Mo</option>
                <option value="512m">512 Mo</option>
                <option value="1g">1 Go</option>
                <option value="2g">2 Go</option>
              </select>
            </div>

            <div className="flex flex-col justify-end space-y-1.5">
              <label className="flex items-center gap-2 cursor-pointer text-slate-300">
                <input
                  type="checkbox"
                  checked={networkDisabled}
                  onChange={(e) => setNetworkDisabled(e.target.checked)}
                  className="rounded border-slate-700 bg-slate-800 text-indigo-500 focus:ring-0"
                />
                <span>Isolation réseau (`--network=none`)</span>
              </label>
              <label className="flex items-center gap-2 cursor-pointer text-slate-300">
                <input
                  type="checkbox"
                  checked={useDocker}
                  onChange={(e) => setUseDocker(e.target.checked)}
                  className="rounded border-slate-700 bg-slate-800 text-indigo-500 focus:ring-0"
                />
                <span>Préférer conteneur Docker</span>
              </label>
              <label className="flex items-center gap-2 cursor-pointer text-slate-300">
                <input
                  type="checkbox"
                  checked={createArtifact}
                  onChange={(e) => setCreateArtifact(e.target.checked)}
                  className="rounded border-slate-700 bg-slate-800 text-indigo-500 focus:ring-0"
                />
                <span>Enregistrer rapport d'artefact</span>
              </label>
            </div>
          </div>
        )}

        {/* Global Error Banner */}
        {error && (
          <div className="p-3 bg-rose-950/50 border border-rose-800/80 rounded-lg text-rose-300 text-xs flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 text-rose-400 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        {/* Results Overview */}
        {result && (
          <div className="space-y-4 pt-2">
            {/* Top metrics summary cards */}
            <div className="grid grid-cols-2 sm:grid-cols-5 gap-3">
              <div
                className={`p-3 rounded-lg border flex items-center justify-between ${
                  result.success
                    ? 'bg-emerald-950/30 border-emerald-800/60 text-emerald-300'
                    : 'bg-rose-950/30 border-rose-800/60 text-rose-300'
                }`}
              >
                <div>
                  <div className="text-[10px] uppercase font-bold text-slate-400">Statut</div>
                  <div className="text-base font-bold flex items-center gap-1.5 mt-0.5">
                    {result.success ? (
                      <>
                        <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                        <span>SUCCÈS</span>
                      </>
                    ) : (
                      <>
                        <XCircle className="w-4 h-4 text-rose-400" />
                        <span>ÉCHEC</span>
                      </>
                    )}
                  </div>
                </div>
                {result.timed_out && (
                  <span className="text-[10px] px-1.5 py-0.5 rounded bg-rose-900/60 text-rose-200">
                    TIMEOUT
                  </span>
                )}
              </div>

              <div className="p-3 rounded-lg bg-slate-950/50 border border-slate-800">
                <div className="text-[10px] uppercase font-bold text-slate-400">Total Tests</div>
                <div className="text-base font-bold text-slate-100 mt-0.5">
                  {result.total_tests}
                </div>
              </div>

              <div className="p-3 rounded-lg bg-slate-950/50 border border-slate-800">
                <div className="text-[10px] uppercase font-bold text-slate-400">Passés</div>
                <div className="text-base font-bold text-emerald-400 mt-0.5">
                  {result.passed_count}
                </div>
              </div>

              <div className="p-3 rounded-lg bg-slate-950/50 border border-slate-800">
                <div className="text-[10px] uppercase font-bold text-slate-400">Échoués / Err</div>
                <div className="text-base font-bold text-rose-400 mt-0.5">
                  {result.failed_count + result.error_count}
                </div>
              </div>

              <div className="p-3 rounded-lg bg-slate-950/50 border border-slate-800">
                <div className="text-[10px] uppercase font-bold text-slate-400">Durée</div>
                <div className="text-base font-bold text-indigo-300 mt-0.5">
                  {result.duration_seconds}s
                </div>
              </div>
            </div>

            {/* Execution environment tags */}
            <div className="flex flex-wrap items-center gap-2 text-xs text-slate-400 px-1">
              <span className="px-2 py-0.5 rounded bg-slate-800 border border-slate-700">
                Mode: {result.executed_in_docker ? 'Docker Conteneur' : 'Sous-processus Local'}
              </span>
              {result.container_id && (
                <span className="px-2 py-0.5 rounded bg-slate-800/80 border border-slate-700 font-mono text-[11px]">
                  Conteneur: {result.container_id}
                </span>
              )}
              {result.details?.fallback_reason && (
                <span className="px-2 py-0.5 rounded bg-amber-950/40 border border-amber-800/60 text-amber-300">
                  Note: {result.details.fallback_reason}
                </span>
              )}
              {result.artifact_id && (
                <span className="px-2 py-0.5 rounded bg-indigo-950/50 border border-indigo-800/60 text-indigo-300">
                  Artefact: {result.artifact_id.slice(0, 8)}...
                </span>
              )}
            </div>

            {/* Navigation Tabs (Cases, Stdout, Stderr) */}
            <div className="border-b border-slate-800 flex gap-4 text-xs font-medium">
              <button
                onClick={() => setActiveConsoleTab('cases')}
                className={`pb-2 transition ${
                  activeConsoleTab === 'cases'
                    ? 'border-b-2 border-indigo-500 text-indigo-400'
                    : 'text-slate-400 hover:text-slate-300'
                }`}
              >
                Cas de test ({result.test_cases.length})
              </button>
              <button
                onClick={() => setActiveConsoleTab('stdout')}
                className={`pb-2 transition ${
                  activeConsoleTab === 'stdout'
                    ? 'border-b-2 border-indigo-500 text-indigo-400'
                    : 'text-slate-400 hover:text-slate-300'
                }`}
              >
                Sortie standard (STDOUT)
              </button>
              <button
                onClick={() => setActiveConsoleTab('stderr')}
                className={`pb-2 transition ${
                  activeConsoleTab === 'stderr'
                    ? 'border-b-2 border-indigo-500 text-indigo-400'
                    : 'text-slate-400 hover:text-slate-300'
                }`}
              >
                Journal d'erreurs (STDERR)
              </button>
            </div>

            {/* Tab: Test Cases List */}
            {activeConsoleTab === 'cases' && (
              <div className="space-y-2 max-h-80 overflow-y-auto pr-1">
                {result.test_cases.length === 0 ? (
                  <div className="p-4 text-center text-xs text-slate-500">
                    Aucun cas de test unitaire individuel détecté dans la sortie.
                  </div>
                ) : (
                  result.test_cases.map((tc, idx) => {
                    const isPassed = tc.status === 'passed'
                    const isExpanded = !!expandedTracebacks[idx]
                    return (
                      <div
                        key={idx}
                        className={`p-3 rounded-lg border text-xs transition ${
                          isPassed
                            ? 'bg-slate-950/40 border-slate-800/80'
                            : 'bg-rose-950/20 border-rose-900/40'
                        }`}
                      >
                        <div
                          className="flex items-center justify-between cursor-pointer"
                          onClick={() => toggleTraceback(idx)}
                        >
                          <div className="flex items-center gap-2">
                            {isPassed ? (
                              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400 shrink-0" />
                            ) : (
                              <XCircle className="w-3.5 h-3.5 text-rose-400 shrink-0" />
                            )}
                            <span className="font-mono font-medium text-slate-200">
                              {tc.name}
                            </span>
                            {tc.file_path && (
                              <span className="text-[11px] text-slate-500 font-mono">
                                ({tc.file_path})
                              </span>
                            )}
                          </div>

                          <div className="flex items-center gap-3">
                            {tc.duration_seconds > 0 && (
                              <span className="text-slate-500 font-mono text-[11px]">
                                {tc.duration_seconds}s
                              </span>
                            )}
                            <span
                              className={`px-1.5 py-0.5 rounded text-[10px] font-bold uppercase ${
                                isPassed
                                  ? 'bg-emerald-950 text-emerald-400'
                                  : 'bg-rose-950 text-rose-400'
                              }`}
                            >
                              {tc.status}
                            </span>
                            {tc.error_message && (
                              <button className="text-slate-400 hover:text-slate-200">
                                {isExpanded ? (
                                  <ChevronDown className="w-3.5 h-3.5" />
                                ) : (
                                  <ChevronRight className="w-3.5 h-3.5" />
                                )}
                              </button>
                            )}
                          </div>
                        </div>

                        {/* Error Traceback */}
                        {isExpanded && tc.error_message && (
                          <pre className="mt-2.5 p-3 rounded bg-slate-950 border border-slate-800 text-[11px] font-mono text-rose-300 overflow-x-auto whitespace-pre-wrap">
                            {tc.error_message}
                          </pre>
                        )}
                      </div>
                    )
                  })
                )}
              </div>
            )}

            {/* Tab: STDOUT */}
            {activeConsoleTab === 'stdout' && (
              <pre className="p-4 rounded-lg bg-slate-950 border border-slate-800 text-xs font-mono text-slate-300 max-h-80 overflow-auto whitespace-pre-wrap">
                {result.stdout || '(Sortie standard vide)'}
              </pre>
            )}

            {/* Tab: STDERR */}
            {activeConsoleTab === 'stderr' && (
              <pre className="p-4 rounded-lg bg-slate-950 border border-slate-800 text-xs font-mono text-rose-300 max-h-80 overflow-auto whitespace-pre-wrap">
                {result.stderr || '(Aucune erreur sur stderr)'}
              </pre>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
