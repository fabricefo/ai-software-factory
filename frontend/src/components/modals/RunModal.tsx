import React, { useState } from 'react'
import { X, Play, Loader2, Sparkles, Terminal } from 'lucide-react'
import { useFactoryStore } from '../../store/useFactoryStore'

interface RunModalProps {
  isOpen: boolean
  onClose: () => void
}

export const RunModal: React.FC<RunModalProps> = ({ isOpen, onClose }) => {
  const activeWorkflow = useFactoryStore((state) => state.activeWorkflow)
  const startCurrentRun = useFactoryStore((state) => state.startCurrentRun)
  const [inputsJson, setInputsJson] = useState<string>(
    JSON.stringify(
      {
        feature_request: 'Ajouter une route d authentification JWT avec refresh tokens',
        target_repo: 'my-project',
        branch: 'feature/auth-jwt',
      },
      null,
      2
    )
  )
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [error, setError] = useState<string | null>(null)

  if (!isOpen) return null

  const handleStart = async () => {
    setIsSubmitting(true)
    setError(null)
    try {
      let parsed = {}
      try {
        parsed = JSON.parse(inputsJson)
      } catch (e: any) {
        setError(`JSON d'entrée invalide : ${e.message}`)
        setIsSubmitting(false)
        return
      }

      await startCurrentRun(parsed)
      onClose()
    } catch (err: any) {
      setError(err.message || 'Erreur lors du démarrage du run')
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4 backdrop-blur-sm animate-in fade-in duration-200">
      <div className="w-full max-w-xl rounded-2xl border border-slate-800 bg-slate-900 shadow-2xl">
        {/* Header */}
        <div className="flex items-center justify-between border-b border-slate-800 px-6 py-4">
          <div className="flex items-center gap-2.5">
            <div className="rounded-lg bg-sky-500/10 p-2 text-sky-400">
              <Sparkles className="h-5 w-5" />
            </div>
            <div>
              <h2 className="text-base font-semibold text-slate-100">
                Lancer l'exécution du workflow
              </h2>
              <p className="text-xs text-slate-400">
                {activeWorkflow?.name || 'Workflow actif'}
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-800 hover:text-white transition"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* Content */}
        <div className="p-6 space-y-4">
          <div>
            <label className="flex items-center justify-between text-xs font-medium text-slate-300">
              <span className="flex items-center gap-1.5">
                <Terminal className="h-3.5 w-3.5 text-sky-400" />
                Paramètres d'entrée (Payload JSON initial)
              </span>
              <span className="text-[10px] text-slate-500 font-mono">Format JSON</span>
            </label>
            <textarea
              rows={8}
              value={inputsJson}
              onChange={(e) => setInputsJson(e.target.value)}
              className="mt-2 w-full rounded-xl border border-slate-800 bg-slate-950 p-3 font-mono text-xs text-sky-300 focus:border-sky-500 focus:outline-none"
              placeholder="{ ... }"
            />
          </div>

          {error && (
            <div className="rounded-lg border border-rose-500/30 bg-rose-500/10 p-3 text-xs text-rose-300">
              {error}
            </div>
          )}

          <div className="rounded-xl border border-slate-800/80 bg-slate-950/50 p-3.5 text-xs text-slate-400 space-y-1">
            <div className="font-semibold text-slate-300">Note d'exécution :</div>
            <p>
              Le moteur LangGraph exécutera les nœuds de façon ordonnée. Si un nœud d'approbation humaine (HITL) est rencontré, l'exécution s'interrompra en attendant votre validation sur la barre d'outils.
            </p>
          </div>
        </div>

        {/* Footer */}
        <div className="flex items-center justify-end gap-3 border-t border-slate-800 px-6 py-4">
          <button
            type="button"
            onClick={onClose}
            className="rounded-lg px-4 py-2 text-xs font-medium text-slate-300 hover:bg-slate-800 transition"
          >
            Annuler
          </button>
          <button
            type="button"
            onClick={handleStart}
            disabled={isSubmitting}
            className="flex items-center gap-2 rounded-lg bg-sky-500 px-4 py-2 text-xs font-semibold text-slate-950 shadow-md shadow-sky-500/20 hover:bg-sky-400 transition disabled:opacity-50"
          >
            {isSubmitting ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <Play className="h-4 w-4 fill-slate-950" />
            )}
            <span>Démarrer le run</span>
          </button>
        </div>
      </div>
    </div>
  )
}
