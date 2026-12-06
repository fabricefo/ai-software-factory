import { memo } from 'react'
import { Handle, Position } from '@xyflow/react'
import type { NodeProps } from '@xyflow/react'
import { Bot, Sparkles, CheckCircle2, Clock, AlertCircle, Loader2 } from 'lucide-react'
import { useFactoryStore } from '../../../store/useFactoryStore'

export const AgentNode = memo(({ id, data, selected }: NodeProps) => {
  const nodeStatuses = useFactoryStore((state) => state.nodeStatuses)
  const agents = useFactoryStore((state) => state.agents)
  const status = nodeStatuses[id] || 'idle'

  const agentDef = agents.find((a) => a.id === data.agent_id)
  const role = agentDef?.role || (data.config as any)?.role || 'Agent IA'
  const skills: string[] = agentDef?.skills || (data.config as any)?.skills || []
  const nodeName = String(data.name || data.label || 'Agent')

  return (
    <div
      className={`relative min-w-[240px] max-w-[280px] rounded-xl border bg-slate-900/95 p-3.5 shadow-xl backdrop-blur-md transition-all duration-200 ${
        selected
          ? 'border-sky-400 ring-2 ring-sky-400/30 shadow-sky-500/20'
          : 'border-slate-700/80 hover:border-slate-600'
      } ${
        status === 'running'
          ? 'border-amber-400 ring-2 ring-amber-400/40 animate-pulse'
          : status === 'success'
          ? 'border-emerald-500/80 shadow-emerald-500/10'
          : status === 'failed'
          ? 'border-rose-500/80 shadow-rose-500/10'
          : ''
      }`}
    >
      {/* Input Handle */}
      <Handle
        type="target"
        position={Position.Left}
        className="!w-3 !h-3 !-left-1.5 !bg-sky-400 !border-2 !border-slate-900"
      />

      {/* Header */}
      <div className="flex items-center justify-between gap-2 border-b border-slate-800 pb-2.5">
        <div className="flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-sky-500/20 text-sky-400 ring-1 ring-sky-500/30">
            <Bot className="h-4 w-4" />
          </div>
          <div>
            <div className="text-xs font-semibold text-slate-100 truncate max-w-[140px]">
              {nodeName}
            </div>
            <div className="text-[10px] text-sky-400/90 font-medium truncate max-w-[140px]">
              {role}
            </div>
          </div>
        </div>

        {/* Status Indicator */}
        <div className="flex items-center">
          {status === 'running' && (
            <span className="flex items-center gap-1 rounded-full bg-amber-500/20 px-2 py-0.5 text-[10px] font-medium text-amber-400 ring-1 ring-amber-500/30">
              <Loader2 className="h-3 w-3 animate-spin" /> Run
            </span>
          )}
          {status === 'success' && (
            <span className="flex items-center gap-1 rounded-full bg-emerald-500/20 px-2 py-0.5 text-[10px] font-medium text-emerald-400 ring-1 ring-emerald-500/30">
              <CheckCircle2 className="h-3 w-3" /> OK
            </span>
          )}
          {status === 'failed' && (
            <span className="flex items-center gap-1 rounded-full bg-rose-500/20 px-2 py-0.5 text-[10px] font-medium text-rose-400 ring-1 ring-rose-500/30">
              <AlertCircle className="h-3 w-3" /> Err
            </span>
          )}
          {status === 'waiting_approval' && (
            <span className="flex items-center gap-1 rounded-full bg-purple-500/20 px-2 py-0.5 text-[10px] font-medium text-purple-400 ring-1 ring-purple-500/30">
              <Clock className="h-3 w-3" /> Pause
            </span>
          )}
          {status === 'idle' && (
            <span className="text-[10px] text-slate-500 font-mono">Agent</span>
          )}
        </div>
      </div>

      {/* Model & Skills preview */}
      <div className="mt-2.5 flex flex-col gap-1.5">
        <div className="flex items-center gap-1.5 text-[10px] text-slate-400">
          <Sparkles className="h-3 w-3 text-amber-400/80" />
          <span className="font-mono text-slate-300">
            {agentDef?.llm_config?.model || 'gpt-4o'}
          </span>
        </div>

        {skills.length > 0 && (
          <div className="flex flex-wrap gap-1 mt-1">
            {skills.slice(0, 2).map((skill) => (
              <span
                key={skill}
                className="rounded bg-slate-800/80 px-1.5 py-0.5 text-[9px] font-mono text-slate-300 border border-slate-700/50 truncate max-w-[110px]"
                title={skill}
              >
                {skill}
              </span>
            ))}
            {skills.length > 2 && (
              <span className="rounded bg-slate-800/50 px-1.5 py-0.5 text-[9px] font-mono text-slate-400">
                +{skills.length - 2}
              </span>
            )}
          </div>
        )}
      </div>

      {/* Output Handle */}
      <Handle
        type="source"
        position={Position.Right}
        className="!w-3 !h-3 !-right-1.5 !bg-sky-400 !border-2 !border-slate-900"
      />
    </div>
  )
})
