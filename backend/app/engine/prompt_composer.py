"""Dynamic Prompt Composer: merges agent role, system prompt, and SKILL.md instructions."""

from typing import Any, Dict, List, Optional, Set
from app.schemas.agent import AgentDefinition
from app.schemas.skill import SkillDefinition
from app.registries.skill_registry import SkillRegistry


class PromptComposer:
    def __init__(self, skill_registry: SkillRegistry):
        self.skill_registry = skill_registry

    def resolve_effective_skills(
        self, agent: AgentDefinition, extra_skills: List[str]
    ) -> List[SkillDefinition]:
        """Compute the deduplicated union of agent skills and node extra skills."""
        combined_names: Set[str] = set(agent.skills) | set(extra_skills)
        resolved: List[SkillDefinition] = []
        for name in sorted(combined_names):
            skill = self.skill_registry.get_skill(name)
            if skill:
                resolved.append(skill)
        return resolved

    def compose_system_prompt(
        self,
        agent: AgentDefinition,
        skills: List[SkillDefinition],
        custom_suffix: str = "",
        tools: Optional[List[Any]] = None,
    ) -> str:
        """Compose the full system prompt by injecting SKILL.md guidelines and MCP tools."""
        import json

        sections = [
            f"# Role: {agent.name} ({agent.role})",
            agent.system_prompt.strip(),
        ]

        if skills:
            sections.append("\n## Applicable Standard Operating Procedures (Skills):")
            for s in skills:
                sections.append(f"\n### [Skill] {s.name}: {s.description}")
                sections.append(s.instructions.strip())

        if tools:
            sections.append("\n## Available External Tools (Model Context Protocol):")
            for t in tools:
                schema_str = json.dumps(t.input_schema) if hasattr(t, "input_schema") else "{}"
                desc = t.description if hasattr(t, "description") and t.description else "No description"
                t_name = getattr(t, "name", str(t))
                sections.append(f"- **{t_name}**: {desc}\n  Parameters: `{schema_str}`")

        if custom_suffix:
            sections.append(f"\n## Node Specific Instructions:\n{custom_suffix.strip()}")

        sections.append(
            "\n## Output Protocol:\n"
            "Return valid JSON formatted according to your role's output expectations. "
            "Ensure deliverables are structured, concrete, and directly usable by downstream agents."
        )

        return "\n\n".join(sections)

    def format_user_prompt(
        self,
        node_id: str,
        state: Dict[str, Any],
        input_mapping: Dict[str, str],
    ) -> str:
        """Construct the user prompt containing input context for this node."""
        import json

        # Extract mapped inputs or relevant state
        extracted_context = {}
        if input_mapping:
            for node_key, state_key in input_mapping.items():
                extracted_context[node_key] = state.get(state_key)
        else:
            # Default: provide previous deliverables and feedback
            for key in [
                "specification",
                "architecture_design",
                "tech_plan",
                "code_changes",
                "code_review",
                "qa_report",
                "security_report",
                "feedback_notes",
                "variables",
            ]:
                if key in state and state[key]:
                    extracted_context[key] = state[key]

        context_json = json.dumps(extracted_context, indent=2, ensure_ascii=False)
        return (
            f"Execution Step: {node_id}\n\n"
            f"Here is the current execution context and previous deliverables:\n"
            f"```json\n{context_json}\n```\n\n"
            f"Please execute your task, generate your structured deliverable, and provide your decision/status."
        )
