import { AgentNode } from './AgentNode'
import { ControlNode } from './ControlNode'

export const nodeTypes = {
  agent: AgentNode,
  agentNode: AgentNode,
  control: ControlNode,
  controlNode: ControlNode,
  approvalNode: ControlNode,
  conditionNode: ControlNode,
  start: ControlNode,
  end: ControlNode,
  condition: ControlNode,
  human_approval: ControlNode,
  code_sandbox: ControlNode,
}
