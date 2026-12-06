"""Skill schema definition compatible with SKILL.md format."""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class SkillMetadata(BaseModel):
    name: Optional[str] = Field(default=None, description="Unique skill identifier, lowercase with hyphens")
    description: Optional[str] = Field(default=None, description="High-level summary of what the skill accomplishes")
    category: Optional[str] = Field(default=None, description="Skill category")
    version: str = Field(default="1.0.0", description="Semver version of the skill")
    author: Optional[str] = Field(default="Software Factory", description="Author or maintainer")
    tags: List[str] = Field(default_factory=list, description="Categorization tags")
    inputs: Dict[str, Any] = Field(default_factory=dict, description="Expected input variables schema")
    outputs: Dict[str, Any] = Field(default_factory=dict, description="Expected output variables schema")
    tools: List[str] = Field(default_factory=list, description="Required tools or MCP capabilities")
    dependencies: List[str] = Field(default_factory=list, description="Prerequisite skills")


class SkillDefinition(BaseModel):
    name: str = Field(..., description="Unique skill identifier")
    description: str = Field(..., description="Short description")
    version: str = Field(default="1.0.0")
    metadata: SkillMetadata = Field(default_factory=lambda: SkillMetadata(name="", description=""))
    instructions: str = Field(..., description="Detailed markdown body with procedural rules and heuristics")
    scripts: Dict[str, str] = Field(default_factory=dict, description="Linked scripts: filename -> script body")
    templates: Dict[str, str] = Field(default_factory=dict, description="Linked templates: filename -> template body")
    references: Dict[str, str] = Field(default_factory=dict, description="Linked reference docs: filename -> doc body")

    def to_skill_md(self) -> str:
        """Serialize into valid SKILL.md markdown with YAML frontmatter."""
        import yaml
        
        frontmatter_dict = {
            "name": self.name,
            "description": self.description,
            "version": self.version,
            "category": self.metadata.category,
            "author": self.metadata.author,
            "tags": self.metadata.tags,
            "inputs": self.metadata.inputs,
            "outputs": self.metadata.outputs,
            "tools": self.metadata.tools,
            "dependencies": self.metadata.dependencies,
        }
        # Filter None values
        frontmatter_dict = {k: v for k, v in frontmatter_dict.items() if v is not None}
        yaml_str = yaml.dump(frontmatter_dict, sort_keys=False, allow_unicode=True).strip()
        return f"---\n{yaml_str}\n---\n\n{self.instructions.strip()}\n"

    @classmethod
    def from_skill_md(cls, content: str) -> "SkillDefinition":
        """Parse a SKILL.md file with YAML frontmatter into a SkillDefinition."""
        import yaml
        
        parts = content.split("---", 2)
        if len(parts) < 3:
            # Fallback if no frontmatter
            return cls(
                name="unnamed-skill",
                description="Parsed skill without frontmatter",
                version="1.0.0",
                instructions=content.strip(),
            )
        
        raw_yaml = parts[1].strip()
        instructions = parts[2].strip()
        data = yaml.safe_load(raw_yaml) or {}
        
        name = data.get("name", "unnamed-skill")
        description = data.get("description", "")
        version = data.get("version", "1.0.0")
        
        meta = SkillMetadata(
            name=name,
            description=description,
            category=data.get("category"),
            version=version,
            author=data.get("author", "Software Factory"),
            tags=data.get("tags", []),
            inputs=data.get("inputs", {}),
            outputs=data.get("outputs", {}),
            tools=data.get("tools", []),
            dependencies=data.get("dependencies", []),
        )
        
        return cls(
            name=name,
            description=description,
            version=version,
            metadata=meta,
            instructions=instructions,
        )
