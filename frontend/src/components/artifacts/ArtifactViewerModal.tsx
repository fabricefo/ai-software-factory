import React, { useState, useMemo } from 'react'
import {
  X,
  Copy,
  Check,
  Download,
  FileText,
  Layers,
  Code2,
  ShieldCheck,
  Bug,
  Cpu,
  FileCode,
  Calendar,
  HardDrive,
  Share2,
  GitCommit,
} from 'lucide-react'
import { marked } from 'marked'
import { DiffViewer } from '../tdd/DiffViewer'
import type { Artifact, ArtifactType, CodePatchPlan, CodePatchOperation } from '../../types'

interface ArtifactViewerModalProps {
  artifact: Artifact | null
  isOpen: boolean
  onClose: () => void
}

export const ArtifactViewerModal: React.FC<ArtifactViewerModalProps> = ({
  artifact,
  isOpen,
  onClose,
}) => {
  const [activeTab, setActiveTab] = useState<'preview' | 'diff' | 'json' | 'meta'>('preview')
  const [copied, setCopied] = useState(false)

  // Detect and format patch plan if available
  const patchPlan = useMemo<CodePatchPlan | null>(() => {
    if (!artifact?.content) return null
    const c = artifact.content
    if (c.operations && Array.isArray(c.operations)) {
      return c as CodePatchPlan
    }
    if (c.test_file_path && c.test_code) {
      const ops: CodePatchOperation[] = [
        {
          file_path: c.test_file_path,
          action: 'create',
          content: c.test_code,
        },
      ]
      if (Array.isArray(c.source_patches)) {
        c.source_patches.forEach((sp: any) => {
          ops.push({
            file_path: sp.file_path,
            action: sp.action || 'patch',
            old_string: sp.old_string,
            new_string: sp.new_string,
            content: sp.content,
          })
        })
      }
      return {
        title: c.feature_name ? `TDD : ${c.feature_name}` : artifact.name,
        description: c.explanation || 'Plan de patch TDD généré',
        operations: ops,
      }
    }
    return null
  }, [artifact])

  if (!isOpen || !artifact) return null

  const getArtifactIcon = (type: ArtifactType) => {
    switch (type) {
      case 'specification':
        return <FileText className="h-5 w-5 text-sky-400" />
      case 'architecture':
        return <Layers className="h-5 w-5 text-indigo-400" />
      case 'tech_plan':
        return <Cpu className="h-5 w-5 text-emerald-400" />
      case 'code_diff':
        return <Code2 className="h-5 w-5 text-amber-400" />
      case 'test_report':
        return <Bug className="h-5 w-5 text-purple-400" />
      case 'security_report':
        return <ShieldCheck className="h-5 w-5 text-rose-400" />
      default:
        return <FileCode className="h-5 w-5 text-slate-400" />
    }
  }

  // Convert structured content to readable markdown if necessary
  const formattedMarkdown = useMemo(() => {
    if (!artifact?.content) return '*Aucun contenu disponible.*'
    if (typeof artifact.content === 'string') return artifact.content

    // If it's a structured object from SDLC schemas
    const c = artifact.content
    let md = ''

    if (c.title) {
      md += `# ${c.title}\n\n`
    }
    if (c.summary) {
      md += `> ${c.summary}\n\n`
    }

    // Specification fields
    if (Array.isArray(c.user_stories) && c.user_stories.length > 0) {
      md += `## 👤 User Stories\n\n`
      c.user_stories.forEach((us: any, i: number) => {
        md += `### ${i + 1}. En tant que **${us.role || 'utilisateur'}**\n`
        md += `- **Je veux** : ${us.action || us.want || ''}\n`
        md += `- **Afin de** : ${us.benefit || us.so_that || ''}\n`
        if (Array.isArray(us.acceptance_criteria)) {
          md += `- **Critères d'acceptation** :\n`
          us.acceptance_criteria.forEach((crit: string) => {
            md += `  - [ ] ${crit}\n`
          })
        }
        md += '\n'
      })
    }

    if (Array.isArray(c.functional_requirements) && c.functional_requirements.length > 0) {
      md += `## 📋 Exigences Fonctionnelles\n\n`
      c.functional_requirements.forEach((req: string) => {
        md += `- ${req}\n`
      })
      md += '\n'
    }

    if (Array.isArray(c.edge_cases) && c.edge_cases.length > 0) {
      md += `## ⚠️ Cas Limites (Edge Cases)\n\n`
      c.edge_cases.forEach((ec: string) => {
        md += `- ${ec}\n`
      })
      md += '\n'
    }

    // Architecture fields
    if (Array.isArray(c.components) && c.components.length > 0) {
      md += `## 🏗️ Composants d'Architecture\n\n`
      c.components.forEach((comp: any) => {
        md += `### ${comp.name || 'Composant'}\n`
        if (comp.description) md += `${comp.description}\n\n`
        if (comp.technology) md += `- **Technologie** : \`${comp.technology}\`\n`
        if (Array.isArray(comp.dependencies) && comp.dependencies.length > 0) {
          md += `- **Dépendances** : ${comp.dependencies.join(', ')}\n`
        }
        md += '\n'
      })
    }

    if (Array.isArray(c.api_contracts) && c.api_contracts.length > 0) {
      md += `## 🔌 Contrats d'API\n\n`
      c.api_contracts.forEach((api: any) => {
        md += `### \`${api.method || 'GET'}\` ${api.endpoint || '/'}\n`
        if (api.description) md += `${api.description}\n\n`
        if (api.request_body) {
          md += `**Corps de requête :**\n\`\`\`json\n${JSON.stringify(api.request_body, null, 2)}\n\`\`\`\n\n`
        }
        if (api.response_body) {
          md += `**Réponse attendue :**\n\`\`\`json\n${JSON.stringify(api.response_body, null, 2)}\n\`\`\`\n\n`
        }
      })
    }

    // Tech Plan fields
    if (Array.isArray(c.implementation_steps) && c.implementation_steps.length > 0) {
      md += `## 🛠️ Étapes d'Implémentation\n\n`
      c.implementation_steps.forEach((step: any, i: number) => {
        md += `### Étape ${i + 1} : ${step.title || step.name || 'Tâche'}\n`
        if (step.description) md += `${step.description}\n\n`
        if (Array.isArray(step.files_to_modify) && step.files_to_modify.length > 0) {
          md += `**Fichiers impactés :**\n`
          step.files_to_modify.forEach((f: string) => {
            md += `- \`${f}\`\n`
          })
          md += '\n'
        }
      })
    }

    // Code Review / QA fields
    if (c.verdict) {
      md += `## ⚖️ Verdict : **${c.verdict.toUpperCase()}**\n\n`
    }
    if (Array.isArray(c.issues) && c.issues.length > 0) {
      md += `## 🔍 Anomalies & Remarques Identifiées\n\n`
      c.issues.forEach((issue: any, i: number) => {
        md += `### ${i + 1}. [${issue.severity || 'INFO'}] ${issue.title || 'Remarque'}\n`
        if (issue.description) md += `${issue.description}\n\n`
        if (issue.recommendation) md += `**Recommandation** : ${issue.recommendation}\n\n`
      })
    }

    if (Array.isArray(c.test_cases) && c.test_cases.length > 0) {
      md += `## 🧪 Scénarios de Test\n\n`
      c.test_cases.forEach((tc: any, i: number) => {
        md += `### Test ${i + 1} : ${tc.name || 'Scénario'}\n`
        if (tc.given) md += `- **Étant donné** : ${tc.given}\n`
        if (tc.when) md += `- **Quand** : ${tc.when}\n`
        if (tc.then) md += `- **Alors** : ${tc.then}\n`
        md += '\n'
      })
    }

    // TDD Code Delivery fields
    if (c.test_framework || c.test_code || (Array.isArray(c.source_patches) && c.source_patches.length > 0)) {
      md += `## 🧪 Tests Unitaires TDD (${c.test_framework || 'pytest'})\n\n`
      if (c.test_file_path) {
        md += `Fichier de test : \`${c.test_file_path}\`\n\n`
      }
      if (c.test_code) {
        md += `\`\`\`${c.test_framework === 'pytest' ? 'python' : 'typescript'}\n${c.test_code}\n\`\`\`\n\n`
      }
      if (Array.isArray(c.source_patches) && c.source_patches.length > 0) {
        md += `## 🛠️ Patches de Code Source (${c.source_patches.length} opération(s))\n\n`
        c.source_patches.forEach((sp: any, i: number) => {
          md += `### ${i + 1}. [${(sp.action || 'patch').toUpperCase()}] \`${sp.file_path}\`\n\n`
          if (sp.old_string) {
            md += `**Recherche (old_string) :**\n\`\`\`\n${sp.old_string}\n\`\`\`\n\n`
          }
          if (sp.new_string) {
            md += `**Remplacement (new_string) :**\n\`\`\`\n${sp.new_string}\n\`\`\`\n\n`
          }
          if (sp.content) {
            md += `**Nouveau contenu :**\n\`\`\`\n${sp.content}\n\`\`\`\n\n`
          }
        })
      }
      if (c.explanation) {
        md += `## 📝 Explication de l'implémentation\n\n${c.explanation}\n\n`
      }
    }

    // Fallback if none of the above matched
    if (!md.trim()) {
      md = `\`\`\`json\n${JSON.stringify(c, null, 2)}\n\`\`\``
    }

    return md
  }, [artifact])

  const htmlContent = useMemo(() => {
    try {
      return marked.parse(formattedMarkdown, { breaks: true, gfm: true })
    } catch {
      return formattedMarkdown
    }
  }, [formattedMarkdown])

  const handleCopy = () => {
    const textToCopy =
      activeTab === 'json'
        ? JSON.stringify(artifact.content, null, 2)
        : formattedMarkdown
    navigator.clipboard.writeText(textToCopy)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  const handleDownload = () => {
    const isJson = activeTab === 'json'
    const content = isJson
      ? JSON.stringify(artifact.content, null, 2)
      : formattedMarkdown
    const extension = isJson ? 'json' : 'md'
    const mimeType = isJson ? 'application/json' : 'text/markdown'

    const blob = new Blob([content], { type: mimeType })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `${artifact.name || artifact.id}.${extension}`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/75 p-6 backdrop-blur-md animate-in fade-in duration-200">
      <div className="flex h-[90vh] w-full max-w-5xl flex-col rounded-2xl border border-slate-800 bg-slate-900 shadow-2xl overflow-hidden">
        {/* Top Header */}
        <div className="flex items-center justify-between border-b border-slate-800 px-6 py-4 bg-slate-900/90">
          <div className="flex items-center gap-3">
            <div className="rounded-xl border border-slate-700/60 bg-slate-800/80 p-2.5">
              {getArtifactIcon(artifact.artifact_type)}
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h2 className="text-base font-bold text-slate-100 font-mono">
                  {artifact.name || artifact.id}
                </h2>
                <span className="rounded-full border border-sky-500/30 bg-sky-500/10 px-2 py-0.5 text-[11px] font-medium text-sky-300">
                  {artifact.artifact_type}
                </span>
              </div>
              <div className="flex items-center gap-4 text-xs text-slate-400 mt-1">
                <span className="flex items-center gap-1 font-mono">
                  <Share2 className="h-3 w-3 text-slate-500" />
                  Nœud source : <span className="text-slate-300">{artifact.node_id}</span>
                </span>
                <span className="flex items-center gap-1 font-mono">
                  <HardDrive className="h-3 w-3 text-slate-500" />
                  {(artifact.size_bytes / 1024).toFixed(1)} KB
                </span>
                <span className="flex items-center gap-1 font-mono">
                  <Calendar className="h-3 w-3 text-slate-500" />
                  {new Date(artifact.created_at).toLocaleString()}
                </span>
              </div>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={handleCopy}
              className="flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs font-medium text-slate-200 hover:bg-slate-700 hover:text-white transition"
              title="Copier le contenu"
            >
              {copied ? <Check className="h-4 w-4 text-emerald-400" /> : <Copy className="h-4 w-4" />}
              <span>{copied ? 'Copié !' : 'Copier'}</span>
            </button>
            <button
              onClick={handleDownload}
              className="flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs font-medium text-slate-200 hover:bg-slate-700 hover:text-white transition"
              title="Télécharger le livrable"
            >
              <Download className="h-4 w-4" />
              <span>Exporter</span>
            </button>
            <button
              onClick={onClose}
              className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-800 hover:text-white transition ml-2"
            >
              <X className="h-5 w-5" />
            </button>
          </div>
        </div>

        {/* Tab Selector */}
        <div className="flex items-center gap-1 border-b border-slate-800 bg-slate-950/60 px-6 py-2">
          <button
            onClick={() => setActiveTab('preview')}
            className={`rounded-lg px-3 py-1.5 text-xs font-medium transition ${
              activeTab === 'preview'
                ? 'bg-sky-500/20 text-sky-300 border border-sky-500/30 font-semibold'
                : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/40'
            }`}
          >
            Aperçu Document (Markdown)
          </button>
          {patchPlan && (
            <button
              onClick={() => setActiveTab('diff')}
              className={`flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-medium transition ${
                activeTab === 'diff'
                  ? 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 font-semibold'
                  : 'text-emerald-400/80 hover:text-emerald-200 hover:bg-emerald-950/40'
              }`}
            >
              <GitCommit className="h-3.5 w-3.5" />
              Diff & Patch TDD ({patchPlan.operations.length})
            </button>
          )}
          <button
            onClick={() => setActiveTab('json')}
            className={`rounded-lg px-3 py-1.5 text-xs font-medium transition ${
              activeTab === 'json'
                ? 'bg-sky-500/20 text-sky-300 border border-sky-500/30 font-semibold'
                : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/40'
            }`}
          >
            Structure JSON Brute
          </button>
          <button
            onClick={() => setActiveTab('meta')}
            className={`rounded-lg px-3 py-1.5 text-xs font-medium transition ${
              activeTab === 'meta'
                ? 'bg-sky-500/20 text-sky-300 border border-sky-500/30 font-semibold'
                : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/40'
            }`}
          >
            Métadonnées d'Audit
          </button>
        </div>

        {/* Tab Body */}
        <div className="flex-1 overflow-y-auto p-6 bg-slate-950/40">
          {activeTab === 'diff' && patchPlan && (
            <div className="max-w-4xl mx-auto">
              <DiffViewer plan={patchPlan} />
            </div>
          )}

          {activeTab === 'preview' && (
            <div
              className="prose prose-invert prose-slate max-w-none text-slate-200 leading-relaxed font-sans
                [&>h1]:text-2xl [&>h1]:font-bold [&>h1]:text-white [&>h1]:border-b [&>h1]:border-slate-800 [&>h1]:pb-2 [&>h1]:mb-4
                [&>h2]:text-lg [&>h2]:font-semibold [&>h2]:text-sky-300 [&>h2]:mt-6 [&>h2]:mb-3
                [&>h3]:text-base [&>h3]:font-medium [&>h3]:text-slate-100 [&>h3]:mt-4 [&>h3]:mb-2
                [&>p]:text-sm [&>p]:text-slate-300 [&>p]:mb-3
                [&>ul]:list-disc [&>ul]:pl-5 [&>ul]:text-sm [&>ul]:space-y-1 [&>ul]:mb-3
                [&>blockquote]:border-l-4 [&>blockquote]:border-sky-500 [&>blockquote]:bg-sky-950/20 [&>blockquote]:p-3 [&>blockquote]:rounded-r-lg [&>blockquote]:italic [&>blockquote]:text-sky-200
                [&>pre]:bg-slate-950 [&>pre]:border [&>pre]:border-slate-800 [&>pre]:p-4 [&>pre]:rounded-xl [&>pre]:text-xs [&>pre]:font-mono
                [&>code]:bg-slate-800 [&>code]:px-1.5 [&>code]:py-0.5 [&>code]:rounded [&>code]:text-xs [&>code]:text-sky-300"
              dangerouslySetInnerHTML={{ __html: htmlContent as string }}
            />
          )}

          {activeTab === 'json' && (
            <pre className="rounded-xl border border-slate-800 bg-slate-950 p-5 font-mono text-xs text-sky-200 overflow-x-auto leading-relaxed">
              {JSON.stringify(artifact.content, null, 2)}
            </pre>
          )}

          {activeTab === 'meta' && (
            <div className="max-w-2xl space-y-4">
              <div className="rounded-xl border border-slate-800 bg-slate-900/60 p-5 space-y-3">
                <h3 className="text-sm font-semibold text-slate-200">
                  Détails du livrable
                </h3>
                <div className="grid grid-cols-2 gap-4 text-xs font-mono">
                  <div>
                    <span className="text-slate-500 block">ID Unique :</span>
                    <span className="text-slate-200">{artifact.id}</span>
                  </div>
                  <div>
                    <span className="text-slate-500 block">Type d'Artefact :</span>
                    <span className="text-sky-400">{artifact.artifact_type}</span>
                  </div>
                  <div>
                    <span className="text-slate-500 block">Run d'Exécution :</span>
                    <span className="text-slate-200">{artifact.run_id}</span>
                  </div>
                  <div>
                    <span className="text-slate-500 block">Nœud Générateur :</span>
                    <span className="text-slate-200">{artifact.node_id}</span>
                  </div>
                  <div>
                    <span className="text-slate-500 block">Taille de l'Empreinte :</span>
                    <span className="text-slate-200">{artifact.size_bytes} octets</span>
                  </div>
                  <div>
                    <span className="text-slate-500 block">Généré le :</span>
                    <span className="text-slate-200">{new Date(artifact.created_at).toISOString()}</span>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
