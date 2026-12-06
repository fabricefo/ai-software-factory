"""Run Manager: orchestrates execution runs, SSE events, and checkpoints."""

import asyncio
from datetime import datetime, timezone
import uuid
from typing import Any, AsyncGenerator, Dict, Optional
from langgraph.checkpoint.memory import MemorySaver

from app.schemas.workflow import WorkflowDefinition
from app.schemas.execution import (
    RunState,
    RunStatus,
    RunEvent,
    NodeExecutionStatus,
    NodeExecutionRecord,
    HumanApprovalRequest,
)
from app.schemas.common import NodeType
from app.engine.compiler import WorkflowCompiler
from app.engine.state import FactoryGraphState


class RunManager:
    def __init__(self, compiler: WorkflowCompiler):
        self.compiler = compiler
        self._runs: Dict[str, RunState] = {}
        self._checkpointers: Dict[str, MemorySaver] = {}
        self._event_queues: Dict[str, asyncio.Queue] = {}
        self._compiled_graphs: Dict[str, Any] = {}

    def get_run(self, run_id: str) -> Optional[RunState]:
        return self._runs.get(run_id)

    def list_runs(self) -> list[RunState]:
        return sorted(
            list(self._runs.values()),
            key=lambda r: r.created_at,
            reverse=True,
        )

    async def create_run(
        self, workflow: WorkflowDefinition, initial_variables: Optional[Dict[str, Any]] = None
    ) -> RunState:
        """Initialize an execution run with a frozen snapshot of the workflow."""
        run_id = f"run_{uuid.uuid4().hex[:10]}"
        
        # Merge workflow variables with initial variables
        vars_merged = dict(workflow.variables)
        if initial_variables:
            vars_merged.update(initial_variables)

        # Freeze workflow snapshot
        frozen_snapshot = workflow.model_copy(deep=True)

        checkpointer = MemorySaver()
        self._checkpointers[run_id] = checkpointer
        
        # Compile graph for this run
        compiled_graph = self.compiler.compile(frozen_snapshot, checkpointer=checkpointer)
        self._compiled_graphs[run_id] = compiled_graph

        node_records = {
            n.id: NodeExecutionRecord(node_id=n.id) for n in workflow.nodes
        }

        run_state = RunState(
            run_id=run_id,
            workflow_id=workflow.id,
            workflow_snapshot=frozen_snapshot,
            status=RunStatus.PENDING,
            state_data={"variables": vars_merged},
            node_records=node_records,
        )
        self._runs[run_id] = run_state
        self._event_queues[run_id] = asyncio.Queue()

        return run_state

    async def start_run(self, run_id: str) -> None:
        """Start run execution in background task."""
        run_state = self.get_run(run_id)
        if not run_state:
            raise ValueError(f"Run {run_id} not found")

        run_state.status = RunStatus.RUNNING
        run_state.started_at = datetime.now(timezone.utc).isoformat()
        await self._emit_event(run_id, "run_status", {"status": RunStatus.RUNNING.value})

        asyncio.create_task(self._execute_run_loop(run_id))

    async def _execute_run_loop(self, run_id: str) -> None:
        run_state = self.get_run(run_id)
        if not run_state:
            return

        compiled_graph = self._compiled_graphs.get(run_id)
        if not compiled_graph:
            run_state.status = RunStatus.FAILED
            run_state.error = "Compiled graph not found for run"
            return
        config = {"configurable": {"thread_id": run_id}}

        initial_state: FactoryGraphState = {
            "run_id": run_id,
            "workflow_id": run_state.workflow_id,
            "iteration": 0,
            "variables": run_state.state_data.get("variables", {}),
            "specification": {},
            "architecture_design": {},
            "tech_plan": {},
            "code_changes": [],
            "code_review": {},
            "qa_report": {},
            "security_report": {},
            "deployment_plan": {},
            "review_status": "pending",
            "qa_status": "pending",
            "security_status": "pending",
            "feedback_notes": [],
            "retry_count": 0,
            "max_retries": 3,
            "waiting_for_human": False,
            "current_node": "",
            "node_history": [],
            "logs": [],
            "tokens_consumed": 0,
            "last_error": None,
        }

        try:
            # Stream execution chunks from LangGraph
            async for chunk in compiled_graph.astream(initial_state, config=config):
                if "__interrupt__" in chunk:
                    await self._handle_interrupt(run_id, run_state, chunk["__interrupt__"])
                    return

                # chunk is dict of {node_name: node_output}
                for node_name, output in chunk.items():
                    run_state.current_node_id = node_name
                    
                    # Update node execution record
                    if node_name in run_state.node_records:
                        rec = run_state.node_records[node_name]
                        rec.status = NodeExecutionStatus.SUCCESS
                        rec.completed_at = datetime.now(timezone.utc).isoformat()
                        rec.outputs = output

                    # Emit node event
                    await self._emit_event(
                        run_id,
                        "node_finish",
                        {"node_id": node_name, "status": "success", "output": output},
                    )

                    # Update overall run state
                    if isinstance(output, dict):
                        run_state.state_data.update(output)
                        if "tokens_consumed" in output:
                            run_state.metrics.total_tokens = output["tokens_consumed"]

            # Completed successfully
            run_state.status = RunStatus.COMPLETED
            run_state.completed_at = datetime.now(timezone.utc).isoformat()
            await self._emit_event(run_id, "run_status", {"status": RunStatus.COMPLETED.value})

        except Exception as e:
            # Check if this was an interrupt for human approval
            from langgraph.errors import GraphInterrupt
            if isinstance(e, GraphInterrupt):
                interrupt_val: Any = e.args[0] if e.args else {}
                await self._handle_interrupt(run_id, run_state, interrupt_val)
                return

            print(f"[RunManager] Execution error in run {run_id}: {e}")
            run_state.status = RunStatus.FAILED
            run_state.error = str(e)
            run_state.completed_at = datetime.now(timezone.utc).isoformat()
            await self._emit_event(
                run_id, "run_status", {"status": RunStatus.FAILED.value, "error": str(e)}
            )

    async def _handle_interrupt(
        self, run_id: str, run_state: RunState, interrupt_payload: Any
    ) -> None:
        """Helper to process LangGraph interrupt data and transition run state."""
        if isinstance(interrupt_payload, (list, tuple)) and interrupt_payload:
            first_item = interrupt_payload[0]
            interrupt_val = getattr(first_item, "value", first_item)
        else:
            interrupt_val = getattr(interrupt_payload, "value", interrupt_payload)

        if not isinstance(interrupt_val, dict):
            interrupt_val = {}

        run_state.status = RunStatus.WAITING_APPROVAL
        node_id = str(interrupt_val.get("node_id", run_state.current_node_id or "human_approval"))
        prompt_msg = str(interrupt_val.get("message", "Human approval required."))
        ctx = interrupt_val.get("context", {}) if isinstance(interrupt_val.get("context"), dict) else {}

        req = HumanApprovalRequest(
            node_id=node_id,
            prompt_message=prompt_msg,
            context=ctx,
        )
        run_state.pending_approval = req

        if node_id in run_state.node_records:
            rec = run_state.node_records[node_id]
            rec.status = NodeExecutionStatus.WAITING_APPROVAL

        await self._emit_event(
            run_id,
            "approval_required",
            {"node_id": node_id, "message": prompt_msg, "context": req.context},
        )

    async def submit_human_approval(
        self, run_id: str, decision: str, feedback: str = ""
    ) -> RunState:
        """Resume an interrupted run following human approval or rejection."""
        run_state = self.get_run(run_id)
        if not run_state:
            raise ValueError(f"Run {run_id} not found")

        if run_state.status != RunStatus.WAITING_APPROVAL:
            raise ValueError(f"Run {run_id} is not waiting for approval")

        compiled_graph = self._compiled_graphs.get(run_id)
        if not compiled_graph:
            raise ValueError(f"Compiled graph not found for run {run_id}")
        config = {"configurable": {"thread_id": run_id}}
        
        from langgraph.types import Command
        resume_cmd = Command(resume={"decision": decision, "feedback": feedback})

        run_state.status = RunStatus.RUNNING
        run_state.pending_approval = None
        await self._emit_event(
            run_id,
            "run_status",
            {"status": RunStatus.RUNNING.value, "resumed_with": decision},
        )

        async def resume_loop():
            try:
                async for chunk in compiled_graph.astream(resume_cmd, config=config):
                    if "__interrupt__" in chunk:
                        await self._handle_interrupt(run_id, run_state, chunk["__interrupt__"])
                        return

                    for node_name, output in chunk.items():
                        run_state.current_node_id = node_name
                        if node_name in run_state.node_records:
                            rec = run_state.node_records[node_name]
                            rec.status = NodeExecutionStatus.SUCCESS
                            rec.outputs = output

                        await self._emit_event(
                            run_id,
                            "node_finish",
                            {"node_id": node_name, "status": "success", "output": output},
                        )
                        if isinstance(output, dict):
                            run_state.state_data.update(output)

                run_state.status = RunStatus.COMPLETED
                run_state.completed_at = datetime.now(timezone.utc).isoformat()
                await self._emit_event(run_id, "run_status", {"status": RunStatus.COMPLETED.value})
            except Exception as e:
                from langgraph.errors import GraphInterrupt
                if isinstance(e, GraphInterrupt):
                    interrupt_val: Any = e.args[0] if e.args else {}
                    await self._handle_interrupt(run_id, run_state, interrupt_val)
                    return

                run_state.status = RunStatus.FAILED
                run_state.error = str(e)
                await self._emit_event(run_id, "run_status", {"status": RunStatus.FAILED.value, "error": str(e)})

        asyncio.create_task(resume_loop())
        return run_state

    async def cancel_run(self, run_id: str) -> RunState:
        """Cancel an in-flight or waiting run."""
        run_state = self.get_run(run_id)
        if not run_state:
            raise ValueError(f"Run {run_id} not found")
        if run_state.status in (RunStatus.COMPLETED, RunStatus.FAILED, RunStatus.CANCELLED):
            return run_state
        run_state.status = RunStatus.CANCELLED
        run_state.completed_at = datetime.now(timezone.utc).isoformat()
        await self._emit_event(run_id, "run_status", {"status": RunStatus.CANCELLED.value})
        return run_state

    async def _emit_event(self, run_id: str, event_type: str, data: Dict[str, Any]) -> None:
        q = self._event_queues.get(run_id)
        if q:
            evt = RunEvent(event_type=event_type, run_id=run_id, data=data)
            await q.put(evt)

    async def stream_events(self, run_id: str) -> AsyncGenerator[str, None]:
        """SSE generator yielding events for the Control Plane."""
        q = self._event_queues.get(run_id)
        if not q:
            return

        run_state = self.get_run(run_id)
        # Emit initial state immediately
        if run_state:
            init_evt = RunEvent(
                event_type="init",
                run_id=run_id,
                data={
                    "status": run_state.status.value,
                    "current_node": run_state.current_node_id,
                    "state": run_state.state_data,
                },
            )
            yield f"data: {init_evt.model_dump_json()}\n\n"
            if run_state.status in (
                RunStatus.COMPLETED,
                RunStatus.FAILED,
                RunStatus.CANCELLED,
            ) and q.empty():
                return

        while True:
            try:
                evt: RunEvent = await asyncio.wait_for(q.get(), timeout=0.5)
                yield f"data: {evt.model_dump_json()}\n\n"
                if evt.event_type == "run_status" and evt.data.get("status") in (
                    RunStatus.COMPLETED.value,
                    RunStatus.FAILED.value,
                    RunStatus.CANCELLED.value,
                ):
                    break
            except asyncio.TimeoutError:
                run_state = self.get_run(run_id)
                if run_state and run_state.status in (
                    RunStatus.COMPLETED,
                    RunStatus.FAILED,
                    RunStatus.CANCELLED,
                ) and q.empty():
                    break
                continue
            except asyncio.CancelledError:
                break
