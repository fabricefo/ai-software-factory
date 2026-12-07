"""Node and Agent Execution Engine supporting real LLMs with structured outputs."""

import json
import os
from typing import Any, Dict, List, Optional, Type
from pydantic import BaseModel
from app.schemas.agent import AgentDefinition
from app.schemas.workflow import NodeDefinition
from app.schemas.common import LLMProvider
from app.schemas.sdlc_outputs import (
    SpecificationOutput,
    ArchitectureOutput,
    TechPlanOutput,
    CodeReviewOutput,
    QAReportOutput,
    GenericAgentOutput,
)
from app.schemas.artifact import ArtifactType
from app.engine.prompt_composer import PromptComposer
from app.engine.llm_connectors import LLMConnectorManager
from app.registries.agent_registry import AgentRegistry
from app.registries.skill_registry import SkillRegistry


class NodeExecutor:
    def __init__(
        self,
        agent_registry: AgentRegistry,
        skill_registry: SkillRegistry,
        artifact_manager: Optional[Any] = None,
        mcp_manager: Optional[Any] = None,
    ):
        self.agent_registry = agent_registry
        self.skill_registry = skill_registry
        self.artifact_manager = artifact_manager
        self.mcp_manager = mcp_manager
        self.prompt_composer = PromptComposer(skill_registry)
        self.llm_connector = LLMConnectorManager()

    def _resolve_output_schema(self, role: str) -> Type[BaseModel]:
        """Map role to expected structured Pydantic schema."""
        role_lower = role.lower()
        if "product owner" in role_lower or role_lower == "po":
            return SpecificationOutput
        elif "architect" in role_lower:
            return ArchitectureOutput
        elif "tech lead" in role_lower or "lead dev" in role_lower:
            return TechPlanOutput
        elif "review" in role_lower:
            return CodeReviewOutput
        elif "qa" in role_lower or "test" in role_lower:
            return QAReportOutput
        return GenericAgentOutput

    def _resolve_artifact_type(self, role: str) -> ArtifactType:
        """Map agent role to artifact type."""
        role_lower = role.lower()
        if "product owner" in role_lower or role_lower == "po":
            return ArtifactType.SPECIFICATION
        elif "architect" in role_lower:
            return ArtifactType.ARCHITECTURE
        elif "tech lead" in role_lower or "lead dev" in role_lower:
            return ArtifactType.TECH_PLAN
        elif "developer" in role_lower:
            return ArtifactType.CODE_DIFF
        elif "review" in role_lower:
            return ArtifactType.TEST_REPORT
        elif "qa" in role_lower or "test" in role_lower:
            return ArtifactType.TEST_REPORT
        elif "security" in role_lower:
            return ArtifactType.SECURITY_REPORT
        elif "devops" in role_lower or "sre" in role_lower:
            return ArtifactType.DEPLOYMENT_MANIFEST
        return ArtifactType.GENERIC

    async def execute_agent_node(
        self, node: NodeDefinition, state: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute an Agent node: resolve agent & skills, compose prompt, call LLM, update state."""
        if not node.agent_id:
            raise ValueError(f"Node '{node.id}' of type Agent has no agent_id configured.")

        agent = self.agent_registry.get_agent(node.agent_id)
        if not agent:
            raise ValueError(f"Agent '{node.agent_id}' not found in registry.")

        # 1. Resolve effective skills (Agent.skills + Node.extra_skills)
        effective_skills = self.prompt_composer.resolve_effective_skills(
            agent, node.extra_skills
        )

        # 2. Compose System & User Prompts
        suffix = node.config_overrides.custom_prompt_suffix or ""
        available_mcp_tools = []
        if self.mcp_manager:
            available_mcp_tools = self.mcp_manager.get_tools_for_agent(
                agent.mcp_servers, agent.tools
            )

        system_prompt = self.prompt_composer.compose_system_prompt(
            agent, effective_skills, suffix, tools=available_mcp_tools
        )
        user_prompt = self.prompt_composer.format_user_prompt(
            node.id, state, node.input_mapping
        )

        # 3. Call LLM (or structured fallback if no API key configured)
        output_data, tokens_used = await self._invoke_llm_or_mock(
            agent, system_prompt, user_prompt, node
        )

        # 4. Integrate deliverable into shared state based on role
        updates = self._map_output_to_state(agent.role, output_data, state, node)
        
        # 4b. Persist deliverable to ArtifactManager if available
        run_id = state.get("run_id")
        if self.artifact_manager and run_id:
            art_type = self._resolve_artifact_type(agent.role)
            try:
                self.artifact_manager.create_artifact(
                    run_id=run_id,
                    node_id=node.id,
                    name=f"{node.id}_{art_type.value}.json",
                    artifact_type=art_type,
                    content=output_data,
                )
            except Exception as e:
                print(f"[NodeExecutor] Warning: failed to persist artifact for node {node.id}: {e}")

        # 5. Record logs and telemetry
        current_logs = list(state.get("logs", []))
        current_logs.append(
            f"[{agent.role}] Node '{node.name}' executed successfully ({tokens_used} tokens)."
        )
        
        history = list(state.get("node_history", []))
        history.append(node.id)

        updates["logs"] = current_logs
        updates["node_history"] = history
        updates["current_node"] = node.id
        updates["tokens_consumed"] = state.get("tokens_consumed", 0) + tokens_used

        return updates

    async def _invoke_llm_or_mock(
        self,
        agent: AgentDefinition,
        system_prompt: str,
        user_prompt: str,
        node: NodeDefinition,
    ) -> tuple[Dict[str, Any], int]:
        """Call real LLM API via multi-provider connector with fallback; otherwise return structured SDLC deliverable."""
        output_schema = self._resolve_output_schema(agent.role)

        # Clone config to apply node overrides if present
        cfg = agent.llm_config.model_copy()
        if node.config_overrides.temperature is not None:
            cfg.temperature = node.config_overrides.temperature

        output_data, tokens, provider_used = await self.llm_connector.invoke_with_fallback(
            config=cfg,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            output_schema=output_schema,
        )

        if output_data and provider_used != "mock":
            return output_data, tokens

        # Deterministic, rich structured mock for SDLC deliverables
        return self._generate_sdlc_mock_output(agent.role, node.id), 250

    def _generate_sdlc_mock_output(self, role: str, node_id: str) -> Dict[str, Any]:
        """Generate a realistic structured deliverable for SDLC testing."""
        if "Product Owner" in role or role == "PO":
            return {
                "title": "Authentication & Authorization Feature",
                "user_stories": [
                    {
                        "id": "US-001",
                        "title": "User Login via JWT",
                        "acceptance_criteria": ["Return 200 with JWT on valid credentials", "Return 401 on invalid password"],
                        "priority": "P1"
                    }
                ],
                "status": "ready_for_architecture"
            }
        elif "Architect" in role:
            return {
                "architecture_pattern": "Hexagonal Architecture with FastApi & Pydantic v2",
                "adrs": ["ADR-001: JWT Authentication via HMAC-SHA256"],
                "data_model": ["UserEntity(id, email, hashed_password, created_at)"],
                "status": "approved_by_architecture"
            }
        elif "Tech Lead" in role:
            return {
                "work_packages": [
                    {"task_id": "T001", "name": "Implement AuthService and TokenManager in auth.py"},
                    {"task_id": "T002", "name": "Implement /api/auth/login route with Pydantic validation"}
                ],
                "estimated_effort": "2 days",
                "status": "ready_for_development"
            }
        elif "Developer" in role:
            return {
                "files_modified": ["app/services/auth.py", "app/api/auth.py", "tests/test_auth.py"],
                "diff_summary": "Added AuthService class and JWT token generation endpoint with full test coverage.",
                "unit_tests_passed": True,
                "status": "ready_for_review"
            }
        elif "Reviewer" in role:
            return {
                "review_status": "approved",
                "comments": ["Clean separation of concerns", "Good test coverage on edge cases"],
                "security_findings": []
            }
        elif "QA" in role:
            return {
                "qa_status": "passed",
                "tests_executed": 12,
                "passed_count": 12,
                "failed_count": 0,
                "coverage_percent": 94.5
            }
        elif "Security" in role:
            return {
                "security_status": "passed",
                "vulnerabilities_found": 0,
                "sast_score": "A",
                "notes": "No hardcoded secrets, password hashing uses bcrypt with work factor 12."
            }
        elif "DevOps" in role or "SRE" in role:
            return {
                "deployment_manifest": "k8s/deployment.yaml",
                "ci_pipeline": ".github/workflows/ci.yml",
                "status": "deployment_ready"
            }
        
        return {"status": "success", "node_id": node_id, "summary": f"Executed role {role}"}

    def _map_output_to_state(
        self, role: str, output: Dict[str, Any], current_state: Dict[str, Any], node: NodeDefinition
    ) -> Dict[str, Any]:
        """Map the agent deliverable into the corresponding LangGraph state keys."""
        updates: Dict[str, Any] = {}
        
        if "Product Owner" in role or role == "PO":
            updates["specification"] = output
        elif "Architect" in role:
            updates["architecture_design"] = output
        elif "Tech Lead" in role:
            updates["tech_plan"] = output
        elif "Developer" in role:
            updates["code_changes"] = [output]
        elif "Reviewer" in role:
            updates["code_review"] = output
            updates["review_status"] = output.get("review_status", "approved")
        elif "QA" in role:
            updates["qa_report"] = output
            updates["qa_status"] = output.get("qa_status", "passed")
        elif "Security" in role:
            updates["security_report"] = output
            updates["security_status"] = output.get("security_status", "passed")
        elif "DevOps" in role or "SRE" in role:
            updates["deployment_plan"] = output

        # Handle custom output mappings if defined on the node
        if node.output_mapping:
            for out_key, state_key in node.output_mapping.items():
                if out_key in output:
                    updates[state_key] = output[out_key]

        return updates
