"""API routes for CI/CD connectors (GitHub Actions, Jenkins, SonarQube)."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel

from app.dependencies import get_cicd_manager
from app.engine.cicd.manager import CICDManager
from app.schemas.cicd import (
    CIProvider,
    CIProviderStatus,
    PipelineLogs,
    PipelineRun,
    PipelineTriggerRequest,
    SonarQubeQualityGate,
)

router = APIRouter(prefix="/api/cicd", tags=["cicd"])


class CancelRunRequest(BaseModel):
    repo_or_project: str
    token: Optional[str] = None
    base_url: Optional[str] = None


@router.get("/status", response_model=List[CIProviderStatus])
async def get_providers_status(
    manager: CICDManager = Depends(get_cicd_manager),
):
    """Returns the readiness and configuration status of all CI/CD connectors."""
    return await manager.get_providers_status()


@router.post("/trigger", response_model=PipelineRun)
async def trigger_pipeline(
    request: PipelineTriggerRequest,
    manager: CICDManager = Depends(get_cicd_manager),
):
    """Triggers a CI/CD pipeline on GitHub Actions or Jenkins."""
    try:
        return await manager.trigger_pipeline(request)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Pipeline trigger failed: {str(e)}")


@router.get("/pipeline/{provider}/{run_id}", response_model=PipelineRun)
async def get_pipeline_status(
    provider: CIProvider,
    run_id: str,
    repo_or_project: str = Query(..., description="Repository or Jenkins Job"),
    token: Optional[str] = Query(None, description="Optional override token"),
    base_url: Optional[str] = Query(None, description="Optional custom base URL"),
    manager: CICDManager = Depends(get_cicd_manager),
):
    """Queries the current status and conclusion of a pipeline run."""
    try:
        return await manager.get_pipeline_status(
            provider=provider,
            run_id=run_id,
            repo_or_project=repo_or_project,
            token=token,
            base_url=base_url,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/pipeline/{provider}/{run_id}/logs", response_model=PipelineLogs)
async def get_pipeline_logs(
    provider: CIProvider,
    run_id: str,
    repo_or_project: str = Query(..., description="Repository or Jenkins Job"),
    token: Optional[str] = Query(None, description="Optional override token"),
    base_url: Optional[str] = Query(None, description="Optional custom base URL"),
    manager: CICDManager = Depends(get_cicd_manager),
):
    """Fetches console or step execution logs for a pipeline run."""
    try:
        return await manager.get_pipeline_logs(
            provider=provider,
            run_id=run_id,
            repo_or_project=repo_or_project,
            token=token,
            base_url=base_url,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/pipeline/{provider}/{run_id}/cancel")
async def cancel_pipeline(
    provider: CIProvider,
    run_id: str,
    body: CancelRunRequest,
    manager: CICDManager = Depends(get_cicd_manager),
):
    """Cancels an in-progress pipeline run."""
    try:
        success = await manager.cancel_pipeline(
            provider=provider,
            run_id=run_id,
            repo_or_project=body.repo_or_project,
            token=body.token,
            base_url=body.base_url,
        )
        return {"cancelled": success}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sonarqube/quality-gate", response_model=SonarQubeQualityGate)
async def get_sonarqube_quality_gate(
    project_key: str = Query(..., description="SonarQube Project Key"),
    token: Optional[str] = Query(None, description="Optional SonarQube token"),
    base_url: Optional[str] = Query(None, description="SonarQube host URL"),
    run_id: Optional[str] = Query(None, description="Run ID to associate artifact with"),
    create_artifact: bool = Query(True, description="Persist report in ArtifactManager"),
    manager: CICDManager = Depends(get_cicd_manager),
):
    """Retrieves SonarQube Quality Gate status and code quality metrics."""
    try:
        return await manager.get_sonarqube_quality_gate(
            project_key=project_key,
            token=token,
            base_url=base_url,
            run_id=run_id,
            create_artifact=create_artifact,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"SonarQube query failed: {str(e)}")
