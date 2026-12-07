"""FastAPI Router for TDD generation, safe patch execution, and rollback."""

from fastapi import APIRouter, Depends, HTTPException
from typing import Any, Dict

from app.dependencies import get_patch_engine
from app.engine.tdd.patch_engine import PatchEngine
from app.engine.tdd.tdd_generator import TDDGenerator
from app.schemas.sdlc_outputs import TDDCodeDeliveryOutput
from app.schemas.tdd import (
    CodePatchPlan,
    PatchExecutionResult,
    RollbackRequest,
    RollbackResult,
    TDDGenerationRequest,
)

router = APIRouter(prefix="/api/tdd", tags=["tdd"])


@router.post("/validate", response_model=PatchExecutionResult)
async def validate_patch(
    plan: CodePatchPlan,
    engine: PatchEngine = Depends(get_patch_engine),
) -> PatchExecutionResult:
    """Dry-run validation of a patch plan with AST syntax checking (no disk modification)."""
    # Force dry_run = True
    plan_copy = plan.model_copy(update={"dry_run": True})
    return engine.execute_plan(plan_copy)


@router.post("/apply", response_model=PatchExecutionResult)
async def apply_patch(
    plan: CodePatchPlan,
    engine: PatchEngine = Depends(get_patch_engine),
) -> PatchExecutionResult:
    """Atomically validates and writes patches to disk with AST verification and rollback."""
    result = engine.execute_plan(plan)
    if not result.success:
        raise HTTPException(
            status_code=400,
            detail={
                "message": result.message,
                "syntax_errors": result.syntax_errors,
                "operations": [op.model_dump() for op in result.operations if not op.success],
            },
        )
    return result


@router.post("/rollback", response_model=RollbackResult)
async def rollback_patches(
    req: RollbackRequest,
    engine: PatchEngine = Depends(get_patch_engine),
) -> RollbackResult:
    """Reverts files to their backup state."""
    result = engine.rollback(req)
    if not result.success:
        raise HTTPException(status_code=400, detail={"errors": result.errors})
    return result


@router.post("/from-delivery", response_model=CodePatchPlan)
async def plan_from_delivery(
    delivery: TDDCodeDeliveryOutput,
    base_dir: str = ".",
    dry_run: bool = False,
) -> CodePatchPlan:
    """Converts a TDD agent deliverable into an executable patch plan."""
    return TDDGenerator.delivery_to_patch_plan(delivery=delivery, base_dir=base_dir, dry_run=dry_run)


@router.post("/prompt-template", response_model=Dict[str, str])
async def get_tdd_prompt_template(req: TDDGenerationRequest) -> Dict[str, str]:
    """Generates the prompt instructions enforcing TDD tests-first and targeted patches."""
    prompt = TDDGenerator.build_tdd_prompt_template(
        feature_name=req.feature_name,
        specification=req.specification,
        acceptance_criteria=req.acceptance_criteria,
        test_framework=req.target_framework,
        target_files=list(req.existing_files.keys()) if req.existing_files else None,
    )
    return {"prompt": prompt}
