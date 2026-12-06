"""API routes for Workflow modeling, JSON and YAML import/export."""

from typing import List, Literal
from fastapi import APIRouter, Body, Depends, HTTPException, Response, status
from app.schemas.workflow import WorkflowDefinition
from app.registries.workflow_registry import WorkflowRegistry
from app.dependencies import get_workflow_registry

router = APIRouter(prefix="/api/workflows", tags=["Workflows"])


@router.get("", response_model=List[WorkflowDefinition])
def list_workflows(registry: WorkflowRegistry = Depends(get_workflow_registry)) -> List[WorkflowDefinition]:
    return registry.list_workflows()


@router.get("/{workflow_id}", response_model=WorkflowDefinition)
def get_workflow(workflow_id: str, registry: WorkflowRegistry = Depends(get_workflow_registry)) -> WorkflowDefinition:
    wf = registry.get_workflow(workflow_id)
    if not wf:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Workflow '{workflow_id}' not found")
    return wf


@router.post("", response_model=WorkflowDefinition, status_code=status.HTTP_201_CREATED)
def create_or_update_workflow(
    workflow: WorkflowDefinition, registry: WorkflowRegistry = Depends(get_workflow_registry)
) -> WorkflowDefinition:
    return registry.register_workflow(workflow, save_to_disk=True)


@router.delete("/{workflow_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_workflow(workflow_id: str, registry: WorkflowRegistry = Depends(get_workflow_registry)) -> None:
    deleted = registry.delete_workflow(workflow_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Workflow '{workflow_id}' not found")


@router.get("/{workflow_id}/export/{export_format}")
def export_workflow(
    workflow_id: str,
    export_format: Literal["json", "yaml"],
    registry: WorkflowRegistry = Depends(get_workflow_registry),
) -> Response:
    if export_format == "json":
        content = registry.export_as_json(workflow_id)
        if not content:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow not found")
        return Response(content=content, media_type="application/json")
    else:
        content = registry.export_as_yaml(workflow_id)
        if not content:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow not found")
        return Response(content=content, media_type="application/x-yaml")


@router.post("/import/{import_format}", response_model=WorkflowDefinition)
def import_workflow(
    import_format: Literal["json", "yaml"],
    content: str = Body(..., media_type="text/plain"),
    registry: WorkflowRegistry = Depends(get_workflow_registry),
) -> WorkflowDefinition:
    try:
        if import_format == "json":
            return registry.import_from_json(content, save_to_disk=True)
        else:
            return registry.import_from_yaml(content, save_to_disk=True)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Failed to import {import_format} workflow: {str(e)}",
        )
