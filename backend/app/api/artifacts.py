"""Artifacts API router for listing and retrieving deliverables."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies import get_artifact_manager
from app.engine.artifact_manager import ArtifactManager
from app.schemas.artifact import Artifact, ArtifactMetadata

router = APIRouter(prefix="/api/runs/{run_id}/artifacts", tags=["artifacts"])


@router.get("", response_model=List[ArtifactMetadata])
async def list_artifacts(
    run_id: str,
    artifact_mgr: ArtifactManager = Depends(get_artifact_manager),
):
    """List all artifacts generated during a workflow run."""
    return artifact_mgr.list_artifacts(run_id)


@router.get("/{artifact_id}", response_model=Artifact)
async def get_artifact(
    run_id: str,
    artifact_id: str,
    artifact_mgr: ArtifactManager = Depends(get_artifact_manager),
):
    """Get a specific artifact and its content."""
    art = artifact_mgr.get_artifact(run_id, artifact_id)
    if not art:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Artifact '{artifact_id}' not found for run '{run_id}'",
        )
    return art
