"""Unit tests for SKILL.md parsing, serialization, and registry."""

import pytest
from app.schemas.skill import SkillDefinition, SkillMetadata
from app.registries.skill_registry import SkillRegistry


def test_skill_md_roundtrip():
    skill = SkillDefinition(
        name="Test Coding Skill",
        description="Write clean code with strict types",
        metadata=SkillMetadata(category="dev", tags=["clean-code", "python"]),
        instructions="# Rules\n1. Follow PEP8\n2. Add types",
    )

    md = skill.to_skill_md()
    assert "name: Test Coding Skill" in md
    assert "clean-code" in md
    assert "# Rules" in md

    # Parse back
    parsed = SkillDefinition.from_skill_md(md)
    assert parsed.name == skill.name
    assert parsed.description == skill.description
    assert parsed.metadata.category == "dev"
    assert parsed.metadata.tags == ["clean-code", "python"]
    assert "# Rules" in parsed.instructions


def test_skill_registry_load(tmp_path):
    registry = SkillRegistry(storage_dir=tmp_path)
    
    s = SkillDefinition(
        name="Analysis",
        description="Analyze system requirements",
        instructions="Analyze carefully."
    )
    registry.register_skill(s, save_to_disk=True)

    # Verify disk persistence
    files = list(tmp_path.glob("*/SKILL.md"))
    assert len(files) == 1
    assert files[0].exists()

    # Reload registry
    new_reg = SkillRegistry(storage_dir=tmp_path)
    loaded = new_reg.get_skill("Analysis")
    assert loaded is not None
    assert loaded.description == "Analyze system requirements"
