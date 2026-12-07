import React, { useState, useEffect } from 'react'
import {
  Activity,
  CheckCircle2,
  AlertCircle,
  Clock,
  UserCheck,
  Check,
  X,
  Loader2,
  Terminal,
  RefreshCw,
  Square,
  FileText,
  Layers,
  Cpu,
  Code2,
  ShieldCheck,
  Bug,
  FileCode,
  Eye,
  FolderOpen,
} from 'lucide-react'
import { useFactoryStore } from '../store/useFactoryStore'
import { ArtifactViewerModal } from '../components/artifacts/ArtifactViewerModal'
import { GitDeliveryPanel } from '../components/git/GitDeliveryPanel'
import { SandboxTestRunner } from '../components/sandbox/SandboxTestRunner'
import { CICDIntegrationPanel } from '../components/cicd/CICDIntegrationPanel'
import type { RunState, ArtifactType } from '../types'

export const RunsView: React.FC = () => {
  const runs = useFactoryStore((state) => state.runs)
  const activeRun = useFactoryStore((state) => state.activeRun)
  const runLogs = useFactoryStore((state) => state.runLogs)
  const loadRuns = useFactoryStore((state) => state.loadRuns)
  const cancelCurrentRun = useFactoryStore((state) => state.cancelCurrentRun)
  const approveCurrentRun = useFactoryStore((state) => state.approveCurrentRun)
  const subscribeToRunStream = useFactoryStore((state) => state.subscribeToRunStream)
  const artifactsByRun = useFactoryStore((state) => state.artifactsByRun)
  const selectedArtifact = useFactoryStore((state) => state.selectedArtifact)
  const isLoadingArtifact = useFactoryStore((state) => state.isLoadingArtifact)
  const loadRunArtifacts = useFactoryStore((state) => state.loadRunArtifacts)
  const selectArtifact = useFactoryStore((state) => state.selectArtifact)
  const clearSelectedArtifact = useFactoryStore((state) => state.clearSelectedArtifact)

  const [selectedRun, setSelectedRun] = useState<RunState | null>(activeRun || runs[0] || null)
  const [feedback, setFeedback] = useState('')
  const [isApproving, setIsApproving] = useState(false)

  useEffect(() => {
    loadRuns()
  }, [loadRuns])

  useEffect(() => {
    if (activeRun) {
      setSelectedRun(activeRun)
    }
  }, [activeRun])

  useEffect(() => {
    if (selectedRun?.run_id) {
      loadRunArtifacts(selectedRun.run_id)
    }
  }, [selectedRun?.run_id, loadRunArtifacts])

  const handleSelectRun = (run: RunState) => {
    setSelectedRun(run)
    if (run.status === 'running' || run.status === 'waiting_approval') {
      subscribeToRunStream(run.run_id)
    }
  }

  const handleApprove = async (decision: 'approved' | 'rejected') => {
    setIsApproving(true)
    try {
      await approveCurrentRun(decision, feedback || undefined)
      setFeedback('')
      await loadRuns()
    } finally {
      setIsApproving(false)
    }
  }

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'running':
        return (
          <span className="flex items-center gap-1.5 rounded-full border border-amber-500/30 bg-amber-500/10 px-2.5 py-0.5 text-xs text-amber-300">
            <Loader2 className="h-3 w-3 animate-spin" />
            En cours
          </span>
        )
      case 'waiting_approval':
        return (
          <span className="flex items-center gap-1.5 rounded-full border border-amber-500/40 bg-amber-500/20 px-2.5 py-0.5 text-xs text-amber-300">
            <UserCheck className="h-3 w-3 animate-pulse" />
            Attente validation
          </span>
        )
      case 'completed':
        return (
          <span className="flex items-center gap-1.5 rounded-full border border-emerald-500/30 bg-emerald-500/10 px-2.5 py-0.5 text-xs text-emerald-400">
            <CheckCircle2 className="h-3 w-3" />
            Terminé
          </span>
        )
      case 'failed':
        return (
          <span className="flex items-center gap-1.5 rounded-full border border-rose-500/30 bg-rose-500/10 px-2.5 py-0.5 text-xs text-rose-400">
            <AlertCircle className="h-3 w-3" />
            Échoué
          </span>
        )
      case 'cancelled':
        return (
          <span className="flex items-center gap-1.5 rounded-full border border-slate-700 bg-slate-800 px-2.5 py-0.5 text-xs text-slate-400">
            <Clock className="h-3 w-3" />
            Annulé
          </span>
        )
      default:
        return (
          <span className="rounded-full bg-slate-800 px-2.5 py-0.5 text-xs text-slate-400">
            {status}
          </span>
        )
    }
  }

  const getArtifactIcon = (type: ArtifactType) => {
    switch (type) {
      case 'specification':
        return <FileText className="h-4 w-4 text-sky-400" />
      case 'architecture':
        return <Layers className="h-4 w-4 text-indigo-400" />
      case 'tech_plan':
        return <Cpu className="h-4 w-4 text-emerald-400" />
      case 'code_diff':
        return <Code2 className="h-4 w-4 text-amber-400" />
      case 'test_report':
        return <Bug className="h-4 w-4 text-purple-400" />
      case 'security_report':
        return <ShieldCheck className="h-4 w-4 text-rose-400" />
      default:
        return <FileCode className="h-4 w-4 text-slate-400" />
    }
  }

  const currentArtifacts = (selectedRun?.run_id && artifactsByRun[selectedRun.run_id]) || []

  return (
    <div className="flex h-[calc(100vh-3.5rem)] w-full overflow-hidden bg-slate-950 text-slate-100">
      {/* Left Runs List */}
      <div className="flex w-96 flex-col border-r border-slate-800 bg-slate-900/50">
        <div className="flex items-center justify-between border-b border-slate-800 p-4">
          <div className="flex items-center gap-2">
            <Activity className="h-5 w-5 text-sky-400" />
            <h2 className="text-base font-semibold text-slate-100">Historique des Runs</h2>
          </div>
          <button
            onClick={() => loadRuns()}
            className="rounded p-1 text-slate-400 hover:bg-slate-800 hover:text-white transition"
            title="Rafraîchir"
          >
            <RefreshCw className="h-4 w-4" />
          </button>
        </div>

        <div className="flex-1 overflow-y-auto p-3 space-y-2">
          {runs.length === 0 ? (
            <div className="p-4 text-center text-xs text-slate-500">
              Aucun run exécuté pour le moment.
            </div>
          ) : (
            runs.map((run) => {
              const isSelected = selectedRun?.run_id === run.run_id
              return (
                <div
                  key={run.run_id}
                  onClick={() => handleSelectRun(run)}
                  className={`cursor-pointer rounded-xl border p-3 transition ${
                    isSelected
                      ? 'border-sky-500/60 bg-sky-950/20 shadow-sm shadow-sky-500/10'
                      : 'border-slate-800/80 bg-slate-900/80 hover:border-slate-700 hover:bg-slate-800/50'
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <span className="font-mono text-xs font-semibold text-slate-200">
                      #{run.run_id.slice(-8)}
                    </span>
                    {getStatusBadge(run.status)}
                  </div>
                  <div className="mt-2 text-xs text-slate-400">
                    Workflow : <span className="font-medium text-slate-300">{run.workflow_id}</span>
                  </div>
                  {run.created_at && (
                    <div className="mt-1 text-[11px] text-slate-500 font-mono">
                      {new Date(run.created_at).toLocaleString()}
                    </div>
                  )}
                </div>
              )
            })
          )}
        </div>
      </div>

      {/* Right Detail Pane */}
      <div className="flex-1 overflow-y-auto p-8">
        {selectedRun ? (
          <div className="max-w-4xl space-y-6">
            {/* Header */}
            <div className="flex items-start justify-between border-b border-slate-800 pb-5">
              <div>
                <div className="flex items-center gap-3">
                  <h1 className="text-xl font-bold font-mono text-slate-100">
                    Run #{selectedRun.run_id}
                  </h1>
                  {getStatusBadge(selectedRun.status)}
                </div>
                <p className="mt-1 text-xs text-slate-400">
                  Workflow source : <span className="font-semibold text-slate-300">{selectedRun.workflow_id}</span>
                </p>
              </div>

              <div className="flex items-center gap-2">
                {selectedRun.status === 'running' && (
                  <button
                    onClick={cancelCurrentRun}
                    className="flex items-center gap-1.5 rounded-lg border border-rose-500/40 bg-rose-500/10 px-3 py-1.5 text-xs font-medium text-rose-300 hover:bg-rose-500/20 transition"
                  >
                    <Square className="h-3.5 w-3.5 fill-rose-300" />
                    <span>Annuler l'exécution</span>
                  </button>
                )}
              </div>
            </div>

            {/* Pending HITL Banner if applicable */}
            {selectedRun.status === 'waiting_approval' && selectedRun.pending_approval && (
              <div className="rounded-xl border border-amber-500/40 bg-amber-500/10 p-5 space-y-4">
                <div className="flex items-center gap-2 text-sm font-semibold text-amber-300">
                  <UserCheck className="h-5 w-5 text-amber-400" />
                  <span>Validation Humaine Requise (Point d'arrêt)</span>
                </div>
                <p className="text-xs text-amber-200">
                  {selectedRun.pending_approval.prompt_message}
                </p>

                {selectedRun.pending_approval.context && (
                  <div className="rounded-lg bg-slate-950/80 p-3 font-mono text-[11px] text-amber-100 overflow-x-auto">
                    {JSON.stringify(selectedRun.pending_approval.context, null, 2)}
                  </div>
                )}

                <div className="flex items-center gap-3">
                  <input
                    type="text"
                    placeholder="Instructions ou commentaires de révision..."
                    value={feedback}
                    onChange={(e) => setFeedback(e.target.value)}
                    className="flex-1 rounded-lg border border-amber-500/30 bg-slate-950 px-3 py-1.5 text-xs text-amber-100 focus:border-amber-400 focus:outline-none"
                  />
                  <button
                    onClick={() => handleApprove('approved')}
                    disabled={isApproving}
                    className="flex items-center gap-1.5 rounded-lg bg-emerald-600 px-4 py-1.5 text-xs font-semibold text-white hover:bg-emerald-500 transition"
                  >
                    <Check className="h-4 w-4" />
                    <span>Approuver</span>
                  </button>
                  <button
                    onClick={() => handleApprove('rejected')}
                    disabled={isApproving}
                    className="flex items-center gap-1.5 rounded-lg bg-rose-600 px-4 py-1.5 text-xs font-semibold text-white hover:bg-rose-500 transition"
                  >
                    <X className="h-4 w-4" />
                    <span>Rejeter</span>
                  </button>
                </div>
              </div>
            )}

            {/* Live Logs / Telemetry */}
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2 text-xs font-semibold text-slate-300">
                  <Terminal className="h-4 w-4 text-sky-400" />
                  <span>Trace télémétrique SSE en temps réel</span>
                </div>
                <span className="text-[11px] text-slate-500 font-mono">
                  {runLogs.length} événements
                </span>
              </div>

              <div className="rounded-xl border border-slate-800 bg-slate-950 p-4 font-mono text-xs max-h-96 overflow-y-auto space-y-2">
                {runLogs.length === 0 ? (
                  <div className="text-slate-600 py-3 text-center">
                    En attente de logs pour ce run...
                  </div>
                ) : (
                  runLogs.map((log) => (
                    <div key={log.id} className="flex items-start gap-2 text-slate-300">
                      <span className="text-slate-500 text-[10px] shrink-0">
                        [{log.timestamp}]
                      </span>
                      <span className="font-semibold text-sky-400 shrink-0">
                        {log.event}:
                      </span>
                      <span className="text-slate-400 truncate">
                        {typeof log.data === 'object' ? JSON.stringify(log.data) : String(log.data)}
                      </span>
                    </div>
                  ))
                )}
              </div>
            </div>

            {/* SDLC Deliverables & Artifacts Section */}
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2 text-xs font-semibold text-slate-300">
                  <FolderOpen className="h-4 w-4 text-sky-400" />
                  <span>Livrables & Artefacts SDLC générés</span>
                  {isLoadingArtifact && <Loader2 className="h-3 w-3 animate-spin text-sky-400" />}
                </div>
                <span className="text-[11px] text-slate-500 font-mono">
                  {currentArtifacts.length} livrable(s)
                </span>
              </div>

              {currentArtifacts.length === 0 ? (
                <div className="rounded-xl border border-slate-800 bg-slate-900/40 p-4 text-center text-xs text-slate-500">
                  Aucun livrable formel produit pour ce run.
                </div>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                  {currentArtifacts.map((art) => (
                    <div
                      key={art.id}
                      onClick={() => selectedRun && selectArtifact(selectedRun.run_id, art.id)}
                      className="group cursor-pointer rounded-xl border border-slate-800/80 bg-slate-900/70 p-4 hover:border-sky-500/50 hover:bg-slate-800/60 transition flex flex-col justify-between"
                    >
                      <div>
                        <div className="flex items-center justify-between mb-2">
                          <div className="flex items-center gap-2">
                            <div className="rounded-lg border border-slate-700 bg-slate-800 p-1.5">
                              {getArtifactIcon(art.artifact_type)}
                            </div>
                            <span className="font-mono text-xs font-semibold text-slate-200 group-hover:text-sky-300 transition">
                              {art.name || art.id}
                            </span>
                          </div>
                          <span className="rounded border border-sky-500/20 bg-sky-500/10 px-2 py-0.5 text-[10px] font-medium text-sky-300">
                            {art.artifact_type}
                          </span>
                        </div>
                        <div className="text-[11px] text-slate-400 font-mono flex items-center justify-between">
                          <span>Nœud : {art.node_id}</span>
                          <span>{(art.size_bytes / 1024).toFixed(1)} KB</span>
                        </div>
                      </div>
                      <div className="mt-3 pt-2 border-t border-slate-800/60 flex items-center justify-end text-xs text-sky-400 group-hover:underline gap-1">
                        <Eye className="h-3.5 w-3.5" />
                        <span>Consulter le document</span>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Git & Pull Request Delivery Section */}
            <GitDeliveryPanel run={selectedRun} />

            {/* Sandbox Isolated Test Runner */}
            <SandboxTestRunner runId={selectedRun.run_id} />

            {/* CI/CD & SonarQube Connectors */}
            <CICDIntegrationPanel runId={selectedRun.run_id} />

            {/* Run State Outputs */}
            {selectedRun.outputs && Object.keys(selectedRun.outputs).length > 0 && (
              <div className="space-y-2">
                <div className="text-xs font-semibold text-slate-300">
                  Résultats & Livrables générés (Outputs)
                </div>
                <pre className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 font-mono text-xs text-slate-300 overflow-x-auto">
                  {JSON.stringify(selectedRun.outputs, null, 2)}
                </pre>
              </div>
            )}
          </div>
        ) : (
          <div className="flex h-full items-center justify-center text-sm text-slate-500">
            Sélectionnez un run dans la colonne de gauche
          </div>
        )}
      </div>

      {/* Artifact Viewer Modal */}
      <ArtifactViewerModal
        artifact={selectedArtifact}
        isOpen={Boolean(selectedArtifact)}
        onClose={clearSelectedArtifact}
      />
    </div>
  )
}
