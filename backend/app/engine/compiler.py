"""Workflow Compiler: dynamically compiles JSON/YAML workflow graphs into executable LangGraph StateGraphs."""

from typing import Any, Callable, Dict, List
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

from app.schemas.workflow import WorkflowDefinition, NodeDefinition, EdgeDefinition
from app.schemas.common import NodeType
from app.engine.state import FactoryGraphState
from app.engine.executor import NodeExecutor
from app.engine.conditions import evaluate_condition


class WorkflowCompiler:
    def __init__(self, executor: NodeExecutor):
        self.executor = executor

    def compile(self, workflow: WorkflowDefinition, checkpointer: Any = None) -> Any:
        """Compile a declarative WorkflowDefinition into a runnable LangGraph graph."""
        builder = StateGraph(FactoryGraphState)
        node_map: Dict[str, NodeDefinition] = {n.id: n for n in workflow.nodes}

        # 1. Identify Start and End nodes
        start_nodes = [n for n in workflow.nodes if n.type == NodeType.START]
        end_nodes = [n for n in workflow.nodes if n.type == NodeType.END]

        start_node_id = start_nodes[0].id if start_nodes else None
        end_node_ids = {n.id for n in end_nodes}

        # 2. Register executable nodes in StateGraph (excluding pure Start/End markers)
        for node in workflow.nodes:
            if node.type in (NodeType.START, NodeType.END):
                continue
            
            node_fn = self._create_node_function(node)
            builder.add_node(node.id, node_fn)

        # 3. Process edges and group outgoing edges by source
        outgoing_edges: Dict[str, List[EdgeDefinition]] = {}
        for edge in workflow.edges:
            outgoing_edges.setdefault(edge.source, []).append(edge)

        # Handle Start edge(s)
        if start_node_id and start_node_id in outgoing_edges:
            for edge in outgoing_edges[start_node_id]:
                target = edge.target
                if target in end_node_ids:
                    builder.add_edge(START, END)
                else:
                    builder.add_edge(START, target)
        elif workflow.nodes:
            # Fallback if no explicit Start node
            first_exec_node = next(
                (n.id for n in workflow.nodes if n.type not in (NodeType.START, NodeType.END)),
                None
            )
            if first_exec_node:
                builder.add_edge(START, first_exec_node)

        # Connect intermediate nodes
        for source_id, edges in outgoing_edges.items():
            if source_id == start_node_id:
                continue
            if source_id in end_node_ids:
                continue

            # Check if source has conditional edges
            has_conditions = any(e.condition for e in edges)
            
            if not has_conditions and len(edges) == 1:
                edge = edges[0]
                target = END if edge.target in end_node_ids else edge.target
                builder.add_edge(source_id, target)
            else:
                # Conditional routing
                router_fn = self._create_conditional_router(edges, end_node_ids)
                # Map target names
                path_map = {}
                for e in edges:
                    t = END if e.target in end_node_ids else e.target
                    path_map[t] = t
                builder.add_conditional_edges(source_id, router_fn, path_map)

        # Connect any leaf nodes to END if they don't have outgoing edges
        for node in workflow.nodes:
            if node.type in (NodeType.START, NodeType.END):
                continue
            if node.id not in outgoing_edges or not outgoing_edges[node.id]:
                builder.add_edge(node.id, END)

        # 4. Compile with checkpointer
        cp = checkpointer or MemorySaver()
        return builder.compile(checkpointer=cp)

    def _create_node_function(self, node: NodeDefinition) -> Callable:
        """Create an async callable function for LangGraph node execution."""
        async def node_runner(state: FactoryGraphState) -> Dict[str, Any]:
            if node.type == NodeType.AGENT:
                return await self.executor.execute_agent_node(node, dict(state))
            
            elif node.type == NodeType.HUMAN_APPROVAL:
                # Check if approval has already been granted in state
                if state.get("human_decision"):
                    decision = state.get("human_decision")
                    feedback = state.get("human_feedback", "")
                    return {
                        "waiting_for_human": False,
                        "review_status": "approved" if decision == "approved" else "rejected",
                        "feedback_notes": list(state.get("feedback_notes", [])) + [feedback] if feedback else state.get("feedback_notes", [])
                    }
                else:
                    # Native LangGraph interrupt
                    from langgraph.types import interrupt
                    approval_data = interrupt({
                        "node_id": node.id,
                        "message": node.human_approval_message or f"Approval required for step '{node.name}'",
                        "context": {
                            "specification": state.get("specification"),
                            "tech_plan": state.get("tech_plan"),
                            "code_changes": state.get("code_changes"),
                            "qa_report": state.get("qa_report"),
                        }
                    })
                    return {
                        "waiting_for_human": False,
                        "human_decision": approval_data.get("decision", "approved"),
                        "human_feedback": approval_data.get("feedback", ""),
                    }

            elif node.type == NodeType.CONDITION:
                # Pure routing condition node: records step
                history = list(state.get("node_history", []))
                history.append(node.id)
                return {"node_history": history, "current_node": node.id}

            # Generic fallback
            history = list(state.get("node_history", []))
            history.append(node.id)
            return {"node_history": history, "current_node": node.id}

        return node_runner

    def _create_conditional_router(
        self, edges: List[EdgeDefinition], end_node_ids: set
    ) -> Callable:
        """Generate a routing function evaluating edges in order."""
        def route(state: FactoryGraphState) -> str:
            default_target = None
            for edge in edges:
                target_str = END if edge.target in end_node_ids else edge.target
                if edge.is_default:
                    default_target = target_str
                if edge.condition:
                    if evaluate_condition(edge.condition, dict(state)):
                        return target_str
                elif not edge.is_default and default_target is None:
                    default_target = target_str

            return default_target or END

        return route
