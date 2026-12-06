import { memo } from 'react'
import { Handle, Position } from '@xyflow/react'
import type { NodeProps } from '@xyflow/react'
import {
  Play,
  CheckCircle2,
  GitBranch,
  UserCheck,
  Code2,
  HelpCircle,
  Clock,
  AlertCircle,
  Loader2,
} from 'lucide-react'
import { useFactoryStore } from '../../../store/useFactoryStore'

export const ControlNode = memo(({ id, data, type, selected }: NodeProps) => {
  const nodeStatuses = useFactoryStore((state) => state.nodeStatuses)
  const status = nodeStatuses[id] || 'idle'

  const actualType = (data.type as string) || type || 'control'
  const label = String(data.label || data.name || actualType)

  const getIconAndStyle = () => {
    switch (actualType) {
      case 'start':
        return {
          icon: <Play className="h-4 w-4 fill-emerald-400 text-emerald-400 ml-0.5" />,
          color: 'emerald',
          border: 'border-emerald-500/50',
          bg: 'bg-emerald-500/10 text-emerald-300 ring-1 ring-emerald-500/30',
          title: 'Début de flux',
        }
      case 'end':
        return {
          icon: <CheckCircle2 className="h-4 w-4 text-rose-400" />,
          color: 'rose',
          border: 'border-rose-500/50',
          bg: 'bg-rose-500/10 text-rose-300 ring-1 ring-rose-500/30',
          title: 'Fin de flux',
        }
      case 'condition':
        return {
          icon: <GitBranch className="h-4 w-4 text-violet-400" />,
          color: 'violet',
          border: 'border-violet-500/50',
          bg: 'bg-violet-500/10 text-violet-300 ring-1 ring-violet-500/30',
          title: 'Condition / Branche',
        }
      case 'human_approval':
        return {
          icon: <UserCheck className="h-4 w-4 text-amber-400" />,
          color: 'amber',
          border: 'border-amber-500/50',
          bg: 'bg-amber-500/10 text-amber-300 ring-1 ring-amber-500/30',
          title: 'Validation Humaine',
        }
      case 'code_sandbox':
        return {
          icon: <Code2 className="h-4 w-4 text-teal-400" />,
          color: 'teal',
          border: 'border-teal-500/50',
          bg: 'bg-teal-500/10 text-teal-300 ring-1 ring-teal-500/30',
          title: 'Bac à sable Code',
        }
      default:
        return {
          icon: <HelpCircle className="h-4 w-4 text-slate-400" />,
          color: 'slate',
          border: 'border-slate-700',
          bg: 'bg-slate-800 text-slate-300',
          title: 'Contrôle',
        }
    }
  }

  const { icon, border, bg, title } = getIconAndStyle()

  return (
    <div
      className={`relative min-w-[190px] max-w-[240px] rounded-xl border bg-slate-900/95 p-3 shadow-lg backdrop-blur-md transition-all duration-200 ${
        selected ? 'border-sky-400 ring-2 ring-sky-400/30 shadow-sky-500/20' : border
      } ${
        status === 'running'
          ? 'ring-2 ring-amber-400/50 animate-pulse'
          : status === 'success'
          ? 'border-emerald-500 shadow-emerald-500/10'
          : status === 'failed'
          ? 'border-rose-500 shadow-rose-500/10'
          : ''
      }`}
    >
      {/* Input Handle (all except 'start') */}
      {actualType !== 'start' && (
        <Handle
          type="target"
          position={Position.Left}
          className="!w-3 !h-3 !-left-1.5 !bg-slate-400 !border-2 !border-slate-900"
        />
      )}

      <div className="flex items-center gap-2.5">
        <div className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-lg ${bg}`}>
          {icon}
        </div>
        <div className="overflow-hidden">
          <div className="text-xs font-semibold text-slate-100 truncate">{label}</div>
          <div className="text-[10px] text-slate-400 truncate">{title}</div>
        </div>

        {/* Status Indicator */}
        <div className="ml-auto flex items-center">
          {status === 'running' && (
            <Loader2 className="h-3.5 w-3.5 animate-spin text-amber-400" />
          )}
          {status === 'success' && <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400" />}
          {status === 'failed' && <AlertCircle className="h-3.5 w-3.5 text-rose-400" />}
          {status === 'idle' && <Clock className="h-3 w-3 text-slate-600" />}
        </div>
      </div>

      {/* Condition Node Expression preview */}
      {actualType === 'condition' && (data.config as any)?.expression && (
        <div className="mt-2 rounded bg-slate-950/70 px-2 py-1 font-mono text-[10px] text-violet-300 truncate">
          if ({(data.config as any).expression})
        </div>
      )}

      {/* Human Approval Node Message */}
      {actualType === 'human_approval' && (data.config as any)?.prompt && (
        <div className="mt-2 rounded bg-slate-950/70 px-2 py-1 text-[10px] text-amber-300/80 line-clamp-2">
          {(data.config as any).prompt}
        </div>
      )}

      {/* Output Handles */}
      {actualType !== 'end' && (
        <>
          {actualType === 'condition' ? (
            <>
              <Handle
                id="true"
                type="source"
                position={Position.Right}
                style={{ top: '35%' }}
                className="!w-3 !h-3 !-right-1.5 !bg-emerald-400 !border-2 !border-slate-900"
              />
              <Handle
                id="false"
                type="source"
                position={Position.Right}
                style={{ top: '65%' }}
                className="!w-3 !h-3 !-right-1.5 !bg-rose-400 !border-2 !border-slate-900"
              />
            </>
          ) : (
            <Handle
              type="source"
              position={Position.Right}
              className="!w-3 !h-3 !-right-1.5 !bg-slate-400 !border-2 !border-slate-900"
            />
          )}
        </>
      )}
    </div>
  )
})
