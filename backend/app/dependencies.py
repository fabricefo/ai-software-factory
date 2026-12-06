"""Application singletons and dependency injection for FastAPI."""

from pathlib import Path
from app.registries.skill_registry import SkillRegistry
from app.registries.agent_registry import AgentRegistry
from app.registries.workflow_registry import WorkflowRegistry
from app.engine.executor import NodeExecutor
from app.engine.compiler import WorkflowCompiler
from app.engine.runner import RunManager

# Paths relative to project root
BASE_DIR = Path(__file__).resolve().parent.parent.parent
SKILLS_DIR = BASE_DIR / "catalogs" / "skills"
AGENTS_DIR = BASE_DIR / "catalogs" / "agents"
WORKFLOWS_DIR = BASE_DIR / "catalogs" / "workflows"

# Initialize singletons
skill_registry = SkillRegistry(storage_dir=SKILLS_DIR)
agent_registry = AgentRegistry(storage_dir=AGENTS_DIR)
workflow_registry = WorkflowRegistry(storage_dir=WORKFLOWS_DIR)

node_executor = NodeExecutor(agent_registry=agent_registry, skill_registry=skill_registry)
workflow_compiler = WorkflowCompiler(executor=node_executor)
run_manager = RunManager(compiler=workflow_compiler)


def get_skill_registry() -> SkillRegistry:
    return skill_registry


def get_agent_registry() -> AgentRegistry:
    return agent_registry


def get_workflow_registry() -> WorkflowRegistry:
    return workflow_registry


def get_run_manager() -> RunManager:
    return run_manager
