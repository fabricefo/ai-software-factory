import React, { useState } from 'react'
import {
  Play,
  Save,
  Plus,
  Loader2,
  CheckCircle2,
  AlertCircle,
  Clock,
  UserCheck,
  Check,
  X,
  Square,
} from 'lucide-react'
import { useFactoryStore } from '../../store/useFactoryStore'

export const CanvasToolbar: React.FC<{ onOpenRunModal: () => void }> = ({
  onOpenRunModal,
}) => {
  const workflows = useFactoryStore((state) => state.workflows)
  const activeWorkflow = useFactoryStore((state) => state.activeWorkflow)
  const selectWorkflow = useFactoryStore((state) => state.selectWorkflow)
  const createNewWorkflow = useFactoryStore((state) => state.createNewWorkflow)
  const saveWorkflow = useFactoryStore((state) => state.saveWorkflow)
  const isSaving = useFactoryStore((state) => state.isSaving)

  const activeRun = useFactoryStore((state) => state.activeRun)
  const cancelCurrentRun = useFactoryStore((state) => state.cancelCurrentRun)
  const approveCurrentRun = useFactoryStore((state) => state.approveCurrentRun)

  const [approvalFeedback, setApprovalFeedback] = useState('')
  const [isApproving, setIsApproving] = useState(false)

  const handleApprove = async (decision: 'approved' | 'rejected') => {
    setIsApproving(true)
    try {
      await approveCurrentRun(decision, approvalFeedback || undefined)
      setApprovalFeedback('')
    } finally {
      setIsApproving(false)
    }
  }

  const isRunning = activeRun?.status === 'running'
  const isWaitingApproval = activeRun?.status === 'waiting_approval'

  return (
    <div className="flex flex-col border-b border-slate-800 bg-slate-900/90 backdrop-blur z-10">
      {/* Main Bar */}
      <div className="flex h-14 items-center justify-between px-4">
        {/* Left: Workflow Selection & Quick Create */}
        <div className="flex items-center gap-3">
          <select
            value={activeWorkflow?.id || ''}
            onChange={(e) => selectWorkflow(e.target.value)}
            className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-1.5 text-xs font-medium text-slate-100 focus:border-sky-500 focus:outline-none"
          >
            {workflows.map((wf) => (
              <option key={wf.id} value={wf.id}>
                {wf.name}
              </option>
            ))}
          </select>

          <button
            onClick={createNewWorkflow}
            className="flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-800/80 px-2.5 py-1.5 text-xs font-medium text-slate-300 hover:bg-slate-700 hover:text-white transition"
          >
            <Plus className="h-3.5 w-3.5" />
            <span>Nouveau</span>
          </button>
        </div>

        {/* Center: Live Run Status Badge */}
        <div className="flex items-center gap-2">
          {activeRun && (
            <div className="flex items-center gap-2 rounded-full border border-slate-800 bg-slate-950/80 px-3 py-1 text-xs">
              {isRunning && (
                <>
                  <Loader2 className="h-3.5 w-3.5 animate-spin text-amber-400" />
                  <span className="text-amber-300 font-mono">Exécution en cours...</span>
                  <button
                    onClick={cancelCurrentRun}
                    className="ml-2 flex items-center gap-1 text-[11px] text-rose-400 hover:text-rose-300"
                  >
                    <Square className="h-3 w-3 fill-rose-400" />
                    <span>Arrêter</span>
                  </button>
                </>
              )}
              {isWaitingApproval && (
                <>
                  <UserCheck className="h-3.5 w-3.5 animate-pulse text-amber-400" />
                  <span className="text-amber-300 font-medium">
                    En attente de validation humaine
                  </span>
                </>
              )}
              {activeRun.status === 'completed' && (
                <>
                  <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400" />
                  <span className="text-emerald-300 font-mono">Succès (Run #{activeRun.run_id.slice(-6)})</span>
                </>
              )}
              {activeRun.status === 'failed' && (
                <>
                  <AlertCircle className="h-3.5 w-3.5 text-rose-400" />
                  <span className="text-rose-300 font-mono">Erreur d'exécution</span>
                </>
              )}
              {activeRun.status === 'cancelled' && (
                <>
                  <Clock className="h-3.5 w-3.5 text-slate-400" />
                  <span className="text-slate-400 font-mono">Annulé</span>
                </>
              )}
            </div>
          )}
        </div>

        {/* Right: Actions (Save, Run) */}
        <div className="flex items-center gap-2.5">
          <button
            onClick={saveWorkflow}
            disabled={isSaving}
            className="flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs font-medium text-slate-200 hover:bg-slate-700 hover:text-white transition disabled:opacity-50"
          >
            {isSaving ? (
              <Loader2 className="h-3.5 w-3.5 animate-spin" />
            ) : (
              <Save className="h-3.5 w-3.5 text-sky-400" />
            )}
            <span>Sauvegarder</span>
          </button>

          <button
            onClick={onOpenRunModal}
            disabled={isRunning}
            className="flex items-center gap-1.5 rounded-lg bg-sky-500 px-3.5 py-1.5 text-xs font-semibold text-slate-950 shadow-md shadow-sky-500/20 hover:bg-sky-400 transition disabled:opacity-50"
          >
            <Play className="h-3.5 w-3.5 fill-slate-950" />
            <span>Lancer l'exécution</span>
          </button>
        </div>
      </div>

      {/* Human In The Loop (HITL) Alert Banner */}
      {isWaitingApproval && activeRun?.pending_approval && (
        <div className="flex items-center justify-between border-t border-amber-500/30 bg-amber-500/10 px-4 py-2 text-xs text-amber-200 animate-in fade-in duration-300">
          <div className="flex items-center gap-2">
            <UserCheck className="h-4 w-4 text-amber-400 shrink-0" />
            <div>
              <span className="font-semibold text-amber-300">Point d'arrêt HITL : </span>
              <span>{activeRun.pending_approval.prompt_message}</span>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <input
              type="text"
              placeholder="Commentaire de revue (optionnel)..."
              value={approvalFeedback}
              onChange={(e) => setApprovalFeedback(e.target.value)}
              className="rounded border border-amber-500/40 bg-slate-950/80 px-2 py-1 text-xs text-amber-100 placeholder-amber-400/50 focus:border-amber-400 focus:outline-none"
            />
            <button
              onClick={() => handleApprove('approved')}
              disabled={isApproving}
              className="flex items-center gap-1 rounded bg-emerald-600 px-2.5 py-1 text-xs font-medium text-white hover:bg-emerald-500 transition"
            >
              <Check className="h-3.5 w-3.5" />
              <span>Valider</span>
            </button>
            <button
              onClick={() => handleApprove('rejected')}
              disabled={isApproving}
              className="flex items-center gap-1 rounded bg-rose-600 px-2.5 py-1 text-xs font-medium text-white hover:bg-rose-500 transition"
            >
              <X className="h-3.5 w-3.5" />
              <span>Rejeter</span>
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
