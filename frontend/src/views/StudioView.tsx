import React, { useState } from 'react'
import { ComponentPalette } from '../components/palette/ComponentPalette'
import { CanvasToolbar } from '../components/canvas/CanvasToolbar'
import { WorkflowCanvas } from '../components/canvas/WorkflowCanvas'
import { NodeInspector } from '../components/inspector/NodeInspector'
import { RunModal } from '../components/modals/RunModal'

export const StudioView: React.FC = () => {
  const [isRunModalOpen, setIsRunModalOpen] = useState(false)

  return (
    <div className="flex h-[calc(100vh-3.5rem)] w-full overflow-hidden bg-slate-950">
      {/* Left Panel: Component Palette */}
      <ComponentPalette />

      {/* Center Panel: Toolbar & Workflow Canvas */}
      <div className="relative flex flex-1 flex-col overflow-hidden">
        <CanvasToolbar onOpenRunModal={() => setIsRunModalOpen(true)} />
        <div className="flex-1 relative">
          <WorkflowCanvas />
        </div>
      </div>

      {/* Right Panel: Contextual Node & Workflow Inspector */}
      <NodeInspector />

      {/* Run Execution Modal */}
      <RunModal
        isOpen={isRunModalOpen}
        onClose={() => setIsRunModalOpen(false)}
      />
    </div>
  )
}
