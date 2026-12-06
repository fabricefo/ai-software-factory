"""API routes for Agent Registry CRUD."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from app.schemas.agent import AgentDefinition
from app.registries.agent_registry import AgentRegistry
from app.dependencies import get_agent_registry

router = APIRouter(prefix="/api/agents", tags=["Agents"])


@router.get("", response_model=List[AgentDefinition])
def list_agents(registry: AgentRegistry = Depends(get_agent_registry)) -> List[AgentDefinition]:
    return registry.list_agents()


@router.get("/{agent_id}", response_model=AgentDefinition)
def get_agent(agent_id: str, registry: AgentRegistry = Depends(get_agent_registry)) -> AgentDefinition:
    agent = registry.get_agent(agent_id)
    if not agent:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Agent '{agent_id}' not found")
    return agent


@router.post("", response_model=AgentDefinition, status_code=status.HTTP_201_CREATED)
def create_or_update_agent(
    agent: AgentDefinition, registry: AgentRegistry = Depends(get_agent_registry)
) -> AgentDefinition:
    return registry.register_agent(agent, save_to_disk=True)


@router.delete("/{agent_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_agent(agent_id: str, registry: AgentRegistry = Depends(get_agent_registry)) -> None:
    deleted = registry.delete_agent(agent_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Agent '{agent_id}' not found")
