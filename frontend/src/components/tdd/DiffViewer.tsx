import React, { useState } from 'react'
import {
  FileCode,
  CheckCircle2,
  AlertCircle,
  Play,
  RotateCcw,
  ShieldCheck,
  ChevronDown,
  ChevronRight,
  FileCheck,
} from 'lucide-react'
import { api } from '../../services/api'
import type { CodePatchPlan, PatchExecutionResult, RollbackResult } from '../../types'

interface DiffViewerProps {
  plan: CodePatchPlan
  onApplied?: () => void
}

export const DiffViewer: React.FC<DiffViewerProps> = ({ plan, onApplied }) => {
  const [validating, setValidating] = useState(false)
  const [applying, setApplying] = useState(false)
  const [rollingBack, setRollingBack] = useState(false)
  const [execResult, setExecResult] = useState<PatchExecutionResult | null>(null)
  const [rollbackResult, setRollbackResult] = useState<RollbackResult | null>(null)
  const [expandedFiles, setExpandedFiles] = useState<Record<string, boolean>>({})
  const [errorMessage, setErrorMessage] = useState<string | null>(null)

  const toggleExpand = (filePath: string) => {
    setExpandedFiles((prev) => ({
      ...prev,
      [filePath]: !prev[filePath],
    }))
  }

  const handleValidate = async () => {
    setValidating(true)
    setErrorMessage(null)
    setRollbackResult(null)
    try {
      const res = await api.validatePatchPlan(plan)
      setExecResult(res)
      // Expand all files with diffs
      const expands: Record<string, boolean> = {}
      res.operations.forEach((op) => {
        expands[op.file_path] = true
      })
      setExpandedFiles(expands)
    } catch (err: any) {
      setErrorMessage(err.message || 'Validation failed')
    } finally {
      setValidating(false)
    }
  }

  const handleApply = async () => {
    setApplying(true)
    setErrorMessage(null)
    setRollbackResult(null)
    try {
      const res = await api.applyPatchPlan(plan)
      setExecResult(res)
      if (onApplied) onApplied()
    } catch (err: any) {
      setErrorMessage(err.message || 'Failed to apply patches')
    } finally {
      setApplying(false)
    }
  }

  const handleRollback = async () => {
    if (!execResult || !execResult.operations) return
    setRollingBack(true)
    setErrorMessage(null)
    try {
      const backups: Record<string, string | null> = {}
      execResult.operations.forEach((op) => {
        if (op.success) {
          backups[op.file_path] = op.original_backup || null
        }
      })
      const rb = await api.rollbackPatch({
        base_dir: plan.base_dir || '.',
        backups,
      })
      setRollbackResult(rb)
    } catch (err: any) {
      setErrorMessage(err.message || 'Rollback failed')
    } finally {
      setRollingBack(false)
    }
  }

  const renderDiffLine = (line: string, index: number) => {
    if (line.startsWith('+') && !line.startsWith('+++')) {
      return (
        <div key={index} className="bg-emerald-950/40 text-emerald-300 font-mono text-xs px-3 py-0.5 border-l-2 border-emerald-500 flex">
          <span className="w-6 select-none opacity-50">+</span>
          <span className="whitespace-pre">{line.slice(1)}</span>
        </div>
      )
    }
    if (line.startsWith('-') && !line.startsWith('---')) {
      return (
        <div key={index} className="bg-rose-950/40 text-rose-300 font-mono text-xs px-3 py-0.5 border-l-2 border-rose-500 flex">
          <span className="w-6 select-none opacity-50">-</span>
          <span className="whitespace-pre">{line.slice(1)}</span>
        </div>
      )
    }
    if (line.startsWith('@@')) {
      return (
        <div key={index} className="bg-sky-950/30 text-sky-400 font-mono text-xs px-3 py-1 font-semibold border-y border-sky-800/30">
          {line}
        </div>
      )
    }
    return (
      <div key={index} className="text-slate-400 font-mono text-xs px-3 py-0.5 flex">
        <span className="w-6 select-none opacity-30"> </span>
        <span className="whitespace-pre">{line}</span>
      </div>
    )
  }

  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/90 overflow-hidden shadow-xl">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 p-4 border-b border-slate-800 bg-slate-950/60">
        <div>
          <div className="flex items-center gap-2">
            <ShieldCheck className="h-4 w-4 text-emerald-400" />
            <h4 className="text-sm font-semibold text-slate-200">{plan.title}</h4>
            <span className="text-xs px-2 py-0.5 rounded-full bg-slate-800 text-slate-300 font-mono border border-slate-700">
              {plan.operations.length} op{plan.operations.length > 1 ? 's' : ''}
            </span>
          </div>
          {plan.description && (
            <p className="text-xs text-slate-400 mt-1 max-w-xl">{plan.description}</p>
          )}
        </div>

        {/* Action Controls */}
        <div className="flex items-center gap-2">
          <button
            onClick={handleValidate}
            disabled={validating || applying}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium border border-sky-500/40 bg-sky-500/10 text-sky-300 hover:bg-sky-500/20 transition-all cursor-pointer disabled:opacity-50"
            title="Dry-run: simule l'application et vérifie la syntaxe AST sans modifier le disque"
          >
            <Play className={`h-3.5 w-3.5 ${validating ? 'animate-spin' : ''}`} />
            {validating ? 'Vérification...' : 'Dry-Run AST'}
          </button>

          <button
            onClick={handleApply}
            disabled={applying || validating}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium bg-emerald-600 hover:bg-emerald-500 text-white shadow-lg shadow-emerald-950/50 transition-all cursor-pointer disabled:opacity-50"
            title="Écrit les patches de manière atomique sur le disque avec rollback automatique en cas d'erreur"
          >
            <FileCheck className="h-3.5 w-3.5" />
            {applying ? 'Application...' : 'Appliquer Patches'}
          </button>

          {execResult && execResult.success && !execResult.dry_run && (
            <button
              onClick={handleRollback}
              disabled={rollingBack}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium border border-rose-500/30 bg-rose-500/10 text-rose-300 hover:bg-rose-500/20 transition-all cursor-pointer disabled:opacity-50"
              title="Restaure les fichiers modifiés à leur état antérieur"
            >
              <RotateCcw className={`h-3.5 w-3.5 ${rollingBack ? 'animate-spin' : ''}`} />
              {rollingBack ? 'Rollback...' : 'Rollback'}
            </button>
          )}
        </div>
      </div>

      {/* Execution Feedback Banner */}
      {execResult && (
        <div
          className={`px-4 py-2.5 border-b text-xs flex items-center justify-between ${
            execResult.success
              ? 'bg-emerald-950/30 border-emerald-800/40 text-emerald-300'
              : 'bg-rose-950/30 border-rose-800/40 text-rose-300'
          }`}
        >
          <div className="flex items-center gap-2">
            {execResult.success ? (
              <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0" />
            ) : (
              <AlertCircle className="h-4 w-4 text-rose-400 shrink-0" />
            )}
            <span>{execResult.message}</span>
            {execResult.dry_run && (
              <span className="px-1.5 py-0.5 rounded bg-sky-900/50 text-sky-300 font-mono text-[10px] border border-sky-700/50">
                DRY-RUN SIMULATION
              </span>
            )}
          </div>
          <div className="text-[11px] opacity-80 font-mono">
            Syntaxe AST : {execResult.syntax_valid ? 'Valide ✓' : 'Invalide ✗'}
          </div>
        </div>
      )}

      {/* Syntax Errors if any */}
      {execResult && execResult.syntax_errors.length > 0 && (
        <div className="p-4 bg-rose-950/20 border-b border-rose-900/40">
          <div className="text-xs font-bold text-rose-300 mb-2">Erreurs de syntaxe détectées :</div>
          <ul className="space-y-1">
            {execResult.syntax_errors.map((err, idx) => (
              <li key={idx} className="text-xs font-mono text-rose-400 bg-slate-950/60 p-2 rounded border border-rose-900/40">
                {err}
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Error Message */}
      {errorMessage && (
        <div className="p-3 bg-rose-950/40 border-b border-rose-800/50 text-rose-300 text-xs flex items-center gap-2">
          <AlertCircle className="h-4 w-4 shrink-0" />
          <span>{errorMessage}</span>
        </div>
      )}

      {/* Rollback Feedback */}
      {rollbackResult && (
        <div className="p-3 bg-sky-950/40 border-b border-sky-800/50 text-sky-300 text-xs flex items-center justify-between">
          <span>
            Rollback effectué : {rollbackResult.restored_files.length} restauré(s), {rollbackResult.deleted_files.length} supprimé(s).
          </span>
        </div>
      )}

      {/* Operations List */}
      <div className="divide-y divide-slate-800/60">
        {plan.operations.map((op, idx) => {
          const res = execResult?.operations.find((o) => o.file_path === op.file_path)
          const isExpanded = !!expandedFiles[op.file_path]
          const diffText = res?.diff

          return (
            <div key={idx} className="bg-slate-900/40">
              {/* File Row Header */}
              <button
                type="button"
                onClick={() => toggleExpand(op.file_path)}
                className="w-full flex items-center justify-between px-4 py-2.5 hover:bg-slate-800/40 transition-colors text-left cursor-pointer"
              >
                <div className="flex items-center gap-2.5 overflow-hidden">
                  {isExpanded ? (
                    <ChevronDown className="h-3.5 w-3.5 text-slate-400 shrink-0" />
                  ) : (
                    <ChevronRight className="h-3.5 w-3.5 text-slate-400 shrink-0" />
                  )}
                  <FileCode className="h-4 w-4 text-slate-400 shrink-0" />
                  <span className="text-xs font-mono text-slate-200 font-medium truncate">
                    {op.file_path}
                  </span>
                  <span
                    className={`text-[10px] uppercase font-mono px-1.5 py-0.5 rounded font-bold ${
                      op.action === 'create'
                        ? 'bg-emerald-950/60 text-emerald-400 border border-emerald-800/50'
                        : op.action === 'delete'
                        ? 'bg-rose-950/60 text-rose-400 border border-rose-800/50'
                        : 'bg-amber-950/60 text-amber-400 border border-amber-800/50'
                    }`}
                  >
                    {op.action}
                  </span>
                </div>

                <div className="flex items-center gap-3 shrink-0">
                  {res && (
                    <span
                      className={`text-xs flex items-center gap-1 font-mono ${
                        res.success ? 'text-emerald-400' : 'text-rose-400'
                      }`}
                    >
                      {res.success ? (
                        <>
                          <CheckCircle2 className="h-3.5 w-3.5" /> Prêt
                        </>
                      ) : (
                        <>
                          <AlertCircle className="h-3.5 w-3.5" /> Erreur
                        </>
                      )}
                    </span>
                  )}
                </div>
              </button>

              {/* Collapsible Diff / Code Content */}
              {isExpanded && (
                <div className="border-t border-slate-800/80 bg-slate-950/80 p-3">
                  {diffText ? (
                    <div className="rounded-lg overflow-x-auto border border-slate-800 bg-slate-950 p-2 font-mono text-xs">
                      {diffText.split('\n').map((line, lIdx) => renderDiffLine(line, lIdx))}
                    </div>
                  ) : (
                    <div className="space-y-2">
                      {op.old_string && (
                        <div>
                          <div className="text-[10px] text-rose-400 uppercase font-mono font-bold mb-1">
                            Ancien bloc (Recherche) :
                          </div>
                          <pre className="p-2 rounded bg-rose-950/20 border border-rose-900/30 text-rose-300 font-mono text-xs overflow-x-auto">
                            {op.old_string}
                          </pre>
                        </div>
                      )}
                      {op.new_string && (
                        <div>
                          <div className="text-[10px] text-emerald-400 uppercase font-mono font-bold mb-1">
                            Nouveau bloc (Remplacement) :
                          </div>
                          <pre className="p-2 rounded bg-emerald-950/20 border border-emerald-900/30 text-emerald-300 font-mono text-xs overflow-x-auto">
                            {op.new_string}
                          </pre>
                        </div>
                      )}
                      {op.content && (
                        <div>
                          <div className="text-[10px] text-emerald-400 uppercase font-mono font-bold mb-1">
                            Contenu complet :
                          </div>
                          <pre className="p-2 rounded bg-slate-950 border border-slate-800 text-slate-300 font-mono text-xs overflow-x-auto max-h-60">
                            {op.content}
                          </pre>
                        </div>
                      )}
                    </div>
                  )}
                </div>
              )}
            </div>
          )
        })}
      </div>
    </div>
  )
}
