import React, { useState, useEffect } from 'react'
import {
  Play,
  CheckCircle2,
  XCircle,
  AlertTriangle,
  RotateCw,
  Terminal,
  ShieldCheck,
  ShieldAlert,
  Loader2,
  ExternalLink,
  StopCircle,
  Clock,
  Layers,
} from 'lucide-react'
import { api } from '../../services/api'
import type {
  CIProvider,
  CIProviderStatus,
  PipelineRun,
  PipelineLogs,
  SonarQubeQualityGate,
} from '../../types'

interface CICDIntegrationPanelProps {
  runId?: string
  defaultRepo?: string
}

export const CICDIntegrationPanel: React.FC<CICDIntegrationPanelProps> = ({
  runId,
  defaultRepo = 'owner/sample-repo',
}) => {
  const [activeTab, setActiveTab] = useState<'pipelines' | 'sonarqube'>('pipelines')
  const [providersStatus, setProvidersStatus] = useState<CIProviderStatus[]>([])
  const [loadingStatus, setLoadingStatus] = useState(false)
  const [statusError, setStatusError] = useState<string | null>(null)

  // Trigger form state
  const [provider, setProvider] = useState<CIProvider>('github_actions')
  const [repoOrProject, setRepoOrProject] = useState(defaultRepo)
  const [refOrBranch, setRefOrBranch] = useState('main')
  const [workflowOrJob, setWorkflowOrJob] = useState('ci.yml')
  const [paramsJson, setParamsJson] = useState('{}')
  const [createArtifact, setCreateArtifact] = useState(true)
  const [isTriggering, setIsTriggering] = useState(false)
  const [triggerError, setTriggerError] = useState<string | null>(null)

  // Active run state
  const [currentRun, setCurrentRun] = useState<PipelineRun | null>(null)
  const [isRefreshingRun, setIsRefreshingRun] = useState(false)
  const [isCancelling, setIsCancelling] = useState(false)

  // Logs state
  const [showLogs, setShowLogs] = useState(false)
  const [logs, setLogs] = useState<PipelineLogs | null>(null)
  const [isLoadingLogs, setIsLoadingLogs] = useState(false)

  // SonarQube state
  const [sonarProjectKey, setSonarProjectKey] = useState('ai-software-factory')
  const [sonarGate, setSonarGate] = useState<SonarQubeQualityGate | null>(null)
  const [isLoadingSonar, setIsLoadingSonar] = useState(false)
  const [sonarError, setSonarError] = useState<string | null>(null)

  useEffect(() => {
    fetchProvidersStatus()
  }, [])

  const fetchProvidersStatus = async () => {
    setLoadingStatus(true)
    setStatusError(null)
    try {
      const data = await api.getCICDStatus()
      setProvidersStatus(data)
    } catch (err: any) {
      setStatusError(err.message || 'Impossible de charger le statut des connecteurs CI/CD')
    } finally {
      setLoadingStatus(false)
    }
  }

  const handleTrigger = async (e: React.FormEvent) => {
    e.preventDefault()
    setIsTriggering(true)
    setTriggerError(null)

    let parsedParams: Record<string, any> = {}
    try {
      if (paramsJson.trim()) {
        parsedParams = JSON.parse(paramsJson)
      }
    } catch {
      setTriggerError('Paramètres JSON invalides')
      setIsTriggering(false)
      return
    }

    try {
      const run = await api.triggerPipeline({
        provider,
        repo_or_project: repoOrProject,
        ref_or_branch: refOrBranch,
        workflow_or_job: workflowOrJob || null,
        parameters: parsedParams,
        run_id: runId || null,
        create_artifact: createArtifact,
      })
      setCurrentRun(run)
      setShowLogs(false)
      setLogs(null)
    } catch (err: any) {
      setTriggerError(err.message || 'Échec du déclenchement du pipeline')
    } finally {
      setIsTriggering(false)
    }
  }

  const handleRefreshRun = async () => {
    if (!currentRun) return
    setIsRefreshingRun(true)
    try {
      const updated = await api.getPipelineStatus(
        currentRun.provider,
        currentRun.id,
        repoOrProject
      )
      setCurrentRun(updated)
    } catch (err: any) {
      console.error('Failed to refresh run:', err)
    } finally {
      setIsRefreshingRun(false)
    }
  }

  const handleCancelRun = async () => {
    if (!currentRun) return
    setIsCancelling(true)
    try {
      await api.cancelPipeline(currentRun.provider, currentRun.id, repoOrProject)
      await handleRefreshRun()
    } catch (err: any) {
      alert(`Erreur d'annulation: ${err.message}`)
    } finally {
      setIsCancelling(false)
    }
  }

  const handleFetchLogs = async () => {
    if (!currentRun) return
    setIsLoadingLogs(true)
    try {
      const logData = await api.getPipelineLogs(
        currentRun.provider,
        currentRun.id,
        repoOrProject
      )
      setLogs(logData)
      setShowLogs(true)
    } catch (err: any) {
      alert(`Erreur lors de la récupération des logs: ${err.message}`)
    } finally {
      setIsLoadingLogs(false)
    }
  }

  const handleInspectSonar = async () => {
    setIsLoadingSonar(true)
    setSonarError(null)
    try {
      const data = await api.getSonarQualityGate(
        sonarProjectKey,
        undefined,
        undefined,
        runId,
        createArtifact
      )
      setSonarGate(data)
    } catch (err: any) {
      setSonarError(err.message || 'Échec de la récupération du Quality Gate SonarQube')
    } finally {
      setIsLoadingSonar(false)
    }
  }

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'success':
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
            <CheckCircle2 className="w-3.5 h-3.5" /> Succès
          </span>
        )
      case 'in_progress':
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-500/10 text-blue-400 border border-blue-500/20 animate-pulse">
            <Loader2 className="w-3.5 h-3.5 animate-spin" /> En cours
          </span>
        )
      case 'queued':
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-amber-500/10 text-amber-400 border border-amber-500/20">
            <Clock className="w-3.5 h-3.5" /> En file d'attente
          </span>
        )
      case 'cancelled':
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-gray-500/10 text-gray-400 border border-gray-500/20">
            <StopCircle className="w-3.5 h-3.5" /> Annulé
          </span>
        )
      case 'failure':
      default:
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-red-500/10 text-red-400 border border-red-500/20">
            <XCircle className="w-3.5 h-3.5" /> Échec
          </span>
        )
    }
  }

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-lg">
      {/* Header with Provider Status Badges */}
      <div className="p-4 bg-slate-950/60 border-b border-slate-800 flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="p-2 bg-indigo-500/10 text-indigo-400 rounded-lg border border-indigo-500/20">
            <Layers className="w-5 h-5" />
          </div>
          <div>
            <h3 className="text-base font-semibold text-slate-100 flex items-center gap-2">
              Connecteurs CI/CD & Qualité
            </h3>
            <p className="text-xs text-slate-400">
              Orchestration GitHub Actions, Jenkins et Quality Gate SonarQube
            </p>
          </div>
        </div>

        {/* Status Pills */}
        <div className="flex items-center gap-2">
          {providersStatus.map((p) => (
            <div
              key={p.provider}
              className={`px-2.5 py-1 rounded-md text-xs font-medium border flex items-center gap-1.5 ${
                p.configured
                  ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20'
                  : 'bg-slate-800/60 text-slate-300 border-slate-700/50'
              }`}
              title={p.details || undefined}
            >
              <div
                className={`w-1.5 h-1.5 rounded-full ${
                  p.configured ? 'bg-emerald-400' : 'bg-amber-400'
                }`}
              />
              <span className="capitalize">{p.provider.replace('_', ' ')}</span>
              {!p.configured && (
                <span className="text-[10px] text-slate-400 font-normal">(simulation)</span>
              )}
            </div>
          ))}
          <button
            onClick={fetchProvidersStatus}
            disabled={loadingStatus}
            className="p-1.5 hover:bg-slate-800 rounded text-slate-400 hover:text-slate-200 transition-colors"
            title="Rafraîchir les statuts"
          >
            <RotateCw className={`w-3.5 h-3.5 ${loadingStatus ? 'animate-spin' : ''}`} />
          </button>
        </div>
      </div>

      {statusError && (
        <div className="p-3 bg-red-500/10 border-b border-red-500/20 text-red-400 text-xs flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 flex-shrink-0" />
          <span>{statusError}</span>
        </div>
      )}

      {/* Tabs */}
      <div className="flex border-b border-slate-800 bg-slate-950/30">
        <button
          onClick={() => setActiveTab('pipelines')}
          className={`flex-1 py-2.5 text-xs font-medium text-center border-b-2 transition-colors flex items-center justify-center gap-2 ${
            activeTab === 'pipelines'
              ? 'border-indigo-500 text-indigo-400 bg-indigo-500/5'
              : 'border-transparent text-slate-400 hover:text-slate-200 hover:bg-slate-800/30'
          }`}
        >
          <Play className="w-3.5 h-3.5" /> Pipelines CI (GitHub / Jenkins)
        </button>
        <button
          onClick={() => setActiveTab('sonarqube')}
          className={`flex-1 py-2.5 text-xs font-medium text-center border-b-2 transition-colors flex items-center justify-center gap-2 ${
            activeTab === 'sonarqube'
              ? 'border-indigo-500 text-indigo-400 bg-indigo-500/5'
              : 'border-transparent text-slate-400 hover:text-slate-200 hover:bg-slate-800/30'
          }`}
        >
          <ShieldCheck className="w-3.5 h-3.5" /> SonarQube Quality Gate
        </button>
      </div>

      <div className="p-5 space-y-6">
        {activeTab === 'pipelines' && (
          <>
            {/* Form */}
            <form onSubmit={handleTrigger} className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-medium text-slate-300 mb-1">
                    Fournisseur CI/CD
                  </label>
                  <select
                    value={provider}
                    onChange={(e) => setProvider(e.target.value as CIProvider)}
                    className="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-xs text-slate-100 focus:outline-none focus:ring-1 focus:ring-indigo-500"
                  >
                    <option value="github_actions">GitHub Actions</option>
                    <option value="jenkins">Jenkins</option>
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-medium text-slate-300 mb-1">
                    {provider === 'github_actions' ? 'Dépôt (owner/repo)' : 'Nom du Job Jenkins'}
                  </label>
                  <input
                    type="text"
                    value={repoOrProject}
                    onChange={(e) => setRepoOrProject(e.target.value)}
                    required
                    placeholder={provider === 'github_actions' ? 'ex: owner/repo' : 'ex: build-pipeline'}
                    className="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-xs text-slate-100 focus:outline-none focus:ring-1 focus:ring-indigo-500"
                  />
                </div>

                <div>
                  <label className="block text-xs font-medium text-slate-300 mb-1">
                    Branche / Référence Git
                  </label>
                  <input
                    type="text"
                    value={refOrBranch}
                    onChange={(e) => setRefOrBranch(e.target.value)}
                    placeholder="main"
                    className="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-xs text-slate-100 focus:outline-none focus:ring-1 focus:ring-indigo-500"
                  />
                </div>

                <div>
                  <label className="block text-xs font-medium text-slate-300 mb-1">
                    Workflow YAML ou Fichier
                  </label>
                  <input
                    type="text"
                    value={workflowOrJob}
                    onChange={(e) => setWorkflowOrJob(e.target.value)}
                    placeholder="ci.yml"
                    className="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-xs text-slate-100 focus:outline-none focus:ring-1 focus:ring-indigo-500"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-medium text-slate-300 mb-1">
                  Paramètres additionnels (JSON)
                </label>
                <input
                  type="text"
                  value={paramsJson}
                  onChange={(e) => setParamsJson(e.target.value)}
                  placeholder='{"ENVIRONMENT": "staging"}'
                  className="w-full font-mono bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-xs text-slate-100 focus:outline-none focus:ring-1 focus:ring-indigo-500"
                />
              </div>

              <div className="flex items-center justify-between pt-2">
                <label className="flex items-center gap-2 cursor-pointer text-xs text-slate-300">
                  <input
                    type="checkbox"
                    checked={createArtifact}
                    onChange={(e) => setCreateArtifact(e.target.checked)}
                    className="rounded bg-slate-800 border-slate-700 text-indigo-600 focus:ring-indigo-500 h-4 w-4"
                  />
                  <span>Créer un artefact SDLC (`DEPLOYMENT_MANIFEST`) pour ce run</span>
                </label>

                <button
                  type="submit"
                  disabled={isTriggering}
                  className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white rounded-lg text-xs font-medium flex items-center gap-2 transition-colors shadow-sm"
                >
                  {isTriggering ? (
                    <>
                      <Loader2 className="w-3.5 h-3.5 animate-spin" />
                      <span>Déclenchement...</span>
                    </>
                  ) : (
                    <>
                      <Play className="w-3.5 h-3.5" />
                      <span>Déclencher le Pipeline</span>
                    </>
                  )}
                </button>
              </div>
            </form>

            {triggerError && (
              <div className="p-3 bg-red-500/10 border border-red-500/20 text-red-400 text-xs rounded-lg flex items-center gap-2">
                <AlertTriangle className="w-4 h-4 flex-shrink-0" />
                <span>{triggerError}</span>
              </div>
            )}

            {/* Active Run Card */}
            {currentRun && (
              <div className="bg-slate-950/70 border border-slate-800 rounded-xl p-4 space-y-4">
                <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800/80 pb-3">
                  <div>
                    <div className="flex items-center gap-2 mb-1">
                      <span className="text-xs font-mono font-medium text-slate-200">
                        {currentRun.id}
                      </span>
                      {getStatusBadge(currentRun.status)}
                    </div>
                    <p className="text-xs text-slate-400">
                      {currentRun.name} • Fournisseur : <span className="capitalize">{currentRun.provider}</span>
                    </p>
                  </div>

                  <div className="flex items-center gap-2">
                    {currentRun.html_url && (
                      <a
                        href={currentRun.html_url}
                        target="_blank"
                        rel="noreferrer"
                        className="p-1.5 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded text-xs flex items-center gap-1 transition-colors"
                        title="Ouvrir dans le navigateur"
                      >
                        <ExternalLink className="w-3.5 h-3.5" />
                      </a>
                    )}
                    <button
                      onClick={handleRefreshRun}
                      disabled={isRefreshingRun}
                      className="px-2.5 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-200 rounded text-xs font-medium flex items-center gap-1.5 transition-colors"
                    >
                      <RotateCw className={`w-3.5 h-3.5 ${isRefreshingRun ? 'animate-spin' : ''}`} />
                      <span>Actualiser</span>
                    </button>
                    {currentRun.status === 'in_progress' && (
                      <button
                        onClick={handleCancelRun}
                        disabled={isCancelling}
                        className="px-2.5 py-1.5 bg-red-600/20 hover:bg-red-600/30 text-red-300 border border-red-500/30 rounded text-xs font-medium flex items-center gap-1.5 transition-colors"
                      >
                        <StopCircle className="w-3.5 h-3.5" />
                        <span>Annuler</span>
                      </button>
                    )}
                    <button
                      onClick={handleFetchLogs}
                      disabled={isLoadingLogs}
                      className="px-2.5 py-1.5 bg-indigo-600/20 hover:bg-indigo-600/30 text-indigo-300 border border-indigo-500/30 rounded text-xs font-medium flex items-center gap-1.5 transition-colors"
                    >
                      <Terminal className="w-3.5 h-3.5" />
                      <span>{showLogs ? 'Masquer logs' : 'Voir logs'}</span>
                    </button>
                  </div>
                </div>

                <div className="grid grid-cols-2 sm:grid-cols-3 gap-2 text-xs">
                  <div className="bg-slate-900/80 p-2.5 rounded border border-slate-800/80">
                    <span className="text-[10px] text-slate-500 uppercase tracking-wide block mb-0.5">
                      Date de lancement
                    </span>
                    <span className="text-slate-300 font-mono text-[11px]">
                      {currentRun.created_at ? new Date(currentRun.created_at).toLocaleTimeString() : 'N/A'}
                    </span>
                  </div>
                  <div className="bg-slate-900/80 p-2.5 rounded border border-slate-800/80">
                    <span className="text-[10px] text-slate-500 uppercase tracking-wide block mb-0.5">
                      Dernière mise à jour
                    </span>
                    <span className="text-slate-300 font-mono text-[11px]">
                      {currentRun.updated_at ? new Date(currentRun.updated_at).toLocaleTimeString() : 'N/A'}
                    </span>
                  </div>
                  <div className="bg-slate-900/80 p-2.5 rounded border border-slate-800/80">
                    <span className="text-[10px] text-slate-500 uppercase tracking-wide block mb-0.5">
                      Durée
                    </span>
                    <span className="text-slate-300 font-mono text-[11px]">
                      {currentRun.duration_seconds != null ? `${currentRun.duration_seconds}s` : 'En continu'}
                    </span>
                  </div>
                </div>

                {/* Console Logs Terminal */}
                {showLogs && (
                  <div className="mt-3 bg-slate-950 border border-slate-800 rounded-lg overflow-hidden">
                    <div className="px-3 py-2 bg-slate-900/90 border-b border-slate-800 flex items-center justify-between text-xs text-slate-400">
                      <span className="flex items-center gap-2 font-mono">
                        <Terminal className="w-3.5 h-3.5 text-indigo-400" />
                        Sortie Console
                      </span>
                      <button
                        onClick={() => setShowLogs(false)}
                        className="text-slate-400 hover:text-slate-200"
                      >
                        Fermer
                      </button>
                    </div>
                    <pre className="p-3 text-[11px] font-mono text-emerald-400 overflow-x-auto max-h-64 whitespace-pre-wrap">
                      {logs ? logs.logs : 'Aucun log disponible pour ce build.'}
                    </pre>
                  </div>
                )}
              </div>
            )}
          </>
        )}

        {activeTab === 'sonarqube' && (
          <div className="space-y-4">
            <div className="flex gap-3">
              <input
                type="text"
                value={sonarProjectKey}
                onChange={(e) => setSonarProjectKey(e.target.value)}
                placeholder="Clé de projet SonarQube (ex: ai-software-factory)"
                className="flex-1 bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-xs text-slate-100 focus:outline-none focus:ring-1 focus:ring-indigo-500"
              />
              <button
                onClick={handleInspectSonar}
                disabled={isLoadingSonar}
                className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white rounded-lg text-xs font-medium flex items-center gap-2 transition-colors shadow-sm"
              >
                {isLoadingSonar ? (
                  <>
                    <Loader2 className="w-3.5 h-3.5 animate-spin" />
                    <span>Inspection...</span>
                  </>
                ) : (
                  <>
                    <ShieldCheck className="w-3.5 h-3.5" />
                    <span>Vérifier Quality Gate</span>
                  </>
                )}
              </button>
            </div>

            {sonarError && (
              <div className="p-3 bg-red-500/10 border border-red-500/20 text-red-400 text-xs rounded-lg flex items-center gap-2">
                <AlertTriangle className="w-4 h-4 flex-shrink-0" />
                <span>{sonarError}</span>
              </div>
            )}

            {sonarGate && (
              <div className="bg-slate-950/70 border border-slate-800 rounded-xl p-4 space-y-4">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    {sonarGate.passed ? (
                      <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                        <ShieldCheck className="w-4 h-4" /> QUALITY GATE PASSED
                      </span>
                    ) : (
                      <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-red-500/10 text-red-400 border border-red-500/20">
                        <ShieldAlert className="w-4 h-4" /> QUALITY GATE FAILED
                      </span>
                    )}
                    <span className="text-xs text-slate-400">
                      Projet : <span className="font-mono text-slate-200">{sonarGate.project_key}</span>
                    </span>
                  </div>

                  {sonarGate.url && (
                    <a
                      href={sonarGate.url}
                      target="_blank"
                      rel="noreferrer"
                      className="text-xs text-indigo-400 hover:text-indigo-300 flex items-center gap-1"
                    >
                      <span>Tableau de bord</span>
                      <ExternalLink className="w-3.5 h-3.5" />
                    </a>
                  )}
                </div>

                {/* Metrics Grid */}
                <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-6 gap-3">
                  {sonarGate.metrics.map((m) => {
                    const isError = m.status === 'ERROR'
                    const isOk = m.status === 'OK'
                    return (
                      <div
                        key={m.metric}
                        className="bg-slate-900/90 border border-slate-800 rounded-lg p-3 text-center"
                      >
                        <span className="text-[10px] text-slate-400 uppercase tracking-wider block mb-1">
                          {m.metric.replace('_', ' ')}
                        </span>
                        <span
                          className={`text-lg font-bold font-mono ${
                            isError ? 'text-red-400' : isOk ? 'text-emerald-400' : 'text-slate-100'
                          }`}
                        >
                          {m.value}
                        </span>
                      </div>
                    )
                  })}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
