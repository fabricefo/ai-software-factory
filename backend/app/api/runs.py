"""API routes for Workflow Execution runs, Human Approvals and SSE Telemetry Streaming."""

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.schemas.execution import (
    RunState,
    CheckpointSnapshot,
    ForkRunRequest,
    ReplayRunRequest,
)
from app.registries.workflow_registry import WorkflowRegistry
from app.engine.runner import RunManager
from app.dependencies import get_run_manager, get_workflow_registry

router = APIRouter(prefix="/api/runs", tags=["Executions"])


class CreateRunRequest(BaseModel):
    workflow_id: str
    initial_variables: Optional[Dict[str, Any]] = None


class HumanApprovalSubmission(BaseModel):
    decision: str  # 'approved' or 'rejected'
    feedback: Optional[str] = ""


@router.get("", response_model=List[RunState])
def list_runs(runner: RunManager = Depends(get_run_manager)) -> List[RunState]:
    return runner.list_runs()


@router.get("/{run_id}", response_model=RunState)
def get_run(run_id: str, runner: RunManager = Depends(get_run_manager)) -> RunState:
    run = runner.get_run(run_id)
    if not run:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Run '{run_id}' not found")
    return run


@router.post("", response_model=RunState, status_code=status.HTTP_201_CREATED)
async def create_run(
    req: CreateRunRequest,
    runner: RunManager = Depends(get_run_manager),
    wf_registry: WorkflowRegistry = Depends(get_workflow_registry),
) -> RunState:
    wf = wf_registry.get_workflow(req.workflow_id)
    if not wf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Workflow '{req.workflow_id}' not found")

    return await runner.create_run(wf, initial_variables=req.initial_variables)


@router.post("/{run_id}/start")
async def start_run(
    run_id: str,
    runner: RunManager = Depends(get_run_manager),
) -> Dict[str, str]:
    try:
        await runner.start_run(run_id)
        return {"status": "started", "run_id": run_id}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get("/{run_id}/stream")
async def stream_run(
    run_id: str,
    runner: RunManager = Depends(get_run_manager),
) -> StreamingResponse:
    run = runner.get_run(run_id)
    if not run:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Run '{run_id}' not found")

    return StreamingResponse(
        runner.stream_events(run_id),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.post("/{run_id}/approve", response_model=RunState)
async def submit_approval(
    run_id: str,
    submission: HumanApprovalSubmission,
    runner: RunManager = Depends(get_run_manager),
) -> RunState:
    try:
        return await runner.submit_human_approval(
            run_id, decision=submission.decision, feedback=submission.feedback or ""
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/{run_id}/cancel", response_model=RunState)
async def cancel_run(
    run_id: str,
    runner: RunManager = Depends(get_run_manager),
) -> RunState:
    try:
        return await runner.cancel_run(run_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get("/{run_id}/checkpoints", response_model=List[CheckpointSnapshot])
async def get_run_checkpoints(
    run_id: str,
    runner: RunManager = Depends(get_run_manager),
) -> List[CheckpointSnapshot]:
    try:
        return await runner.get_checkpoints(run_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get("/{run_id}/checkpoints/{checkpoint_id}", response_model=CheckpointSnapshot)
async def get_run_checkpoint(
    run_id: str,
    checkpoint_id: str,
    runner: RunManager = Depends(get_run_manager),
) -> CheckpointSnapshot:
    try:
        cp = await runner.get_checkpoint(run_id, checkpoint_id)
        if not cp:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Checkpoint '{checkpoint_id}' not found",
            )
        return cp
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.post("/{run_id}/checkpoints/{checkpoint_id}/fork", response_model=RunState)
async def fork_from_checkpoint(
    run_id: str,
    checkpoint_id: str,
    req: Optional[ForkRunRequest] = None,
    runner: RunManager = Depends(get_run_manager),
) -> RunState:
    try:
        override = req.override_inputs if req else None
        return await runner.fork_run_from_checkpoint(
            run_id=run_id,
            checkpoint_id=checkpoint_id,
            override_inputs=override,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/{run_id}/checkpoints/{checkpoint_id}/replay", response_model=RunState)
async def replay_from_checkpoint(
    run_id: str,
    checkpoint_id: str,
    req: Optional[ReplayRunRequest] = None,
    runner: RunManager = Depends(get_run_manager),
) -> RunState:
    try:
        override = req.override_inputs if req else None
        return await runner.replay_from_checkpoint(
            run_id=run_id,
            checkpoint_id=checkpoint_id,
            override_inputs=override,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


