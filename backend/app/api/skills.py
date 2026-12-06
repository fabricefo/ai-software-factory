"""API routes for Skill Registry CRUD and SKILL.md compatibility."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, Response, status
from app.schemas.skill import SkillDefinition
from app.registries.skill_registry import SkillRegistry
from app.dependencies import get_skill_registry

router = APIRouter(prefix="/api/skills", tags=["Skills"])


@router.get("", response_model=List[SkillDefinition])
def list_skills(registry: SkillRegistry = Depends(get_skill_registry)) -> List[SkillDefinition]:
    return registry.list_skills()


@router.get("/{name}", response_model=SkillDefinition)
def get_skill(name: str, registry: SkillRegistry = Depends(get_skill_registry)) -> SkillDefinition:
    skill = registry.get_skill(name)
    if not skill:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Skill '{name}' not found")
    return skill


@router.get("/{name}/raw", response_class=Response)
def get_raw_skill_md(name: str, registry: SkillRegistry = Depends(get_skill_registry)) -> Response:
    skill = registry.get_skill(name)
    if not skill:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Skill '{name}' not found")
    return Response(content=skill.to_skill_md(), media_type="text/markdown")


@router.post("", response_model=SkillDefinition, status_code=status.HTTP_201_CREATED)
def create_or_update_skill(
    skill: SkillDefinition, registry: SkillRegistry = Depends(get_skill_registry)
) -> SkillDefinition:
    return registry.register_skill(skill, save_to_disk=True)


@router.delete("/{name}", status_code=status.HTTP_204_NO_CONTENT)
def delete_skill(name: str, registry: SkillRegistry = Depends(get_skill_registry)) -> None:
    deleted = registry.delete_skill(name)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Skill '{name}' not found")
