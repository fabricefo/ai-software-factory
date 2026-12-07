"""Application singletons and dependency injection for FastAPI."""

import os
from pathlib import Path
from app.registries.skill_registry import SkillRegistry
from app.registries.agent_registry import AgentRegistry
from app.registries.workflow_registry import WorkflowRegistry
from app.engine.executor import NodeExecutor
from app.engine.compiler import WorkflowCompiler
from app.engine.runner import RunManager
from app.engine.artifact_manager import ArtifactManager
from app.engine.checkpointer import CheckpointerProvider
from app.engine.mcp.manager import MCPClientManager
from app.engine.git import GitConnector
from app.engine.tdd import PatchEngine
from app.engine.sandbox import SandboxEngine
from app.engine.cicd import CICDManager

# Paths relative to project root (or configured via FACTORY_BASE_DIR / FACTORY_SKILLS_DIR)
_env_base = os.getenv("FACTORY_BASE_DIR")
if _env_base:
    BASE_DIR = Path(_env_base).resolve()
else:
    _candidate = Path(__file__).resolve().parent.parent.parent
    if (_candidate / "catalogs").exists():
        BASE_DIR = _candidate
    else:
        BASE_DIR = Path(__file__).resolve().parent.parent

_env_skills = os.getenv("FACTORY_SKILLS_DIR")
SKILLS_DIR = Path(_env_skills).resolve() if _env_skills else (BASE_DIR / "catalogs" / "skills")
AGENTS_DIR = BASE_DIR / "catalogs" / "agents"
WORKFLOWS_DIR = BASE_DIR / "catalogs" / "workflows"
ARTIFACTS_DIR = BASE_DIR / "artifacts"
MCP_CONFIG_FILE = BASE_DIR / "catalogs" / "mcp_servers.json"

# Initialize singletons
checkpointer_provider = CheckpointerProvider()
skill_registry = SkillRegistry(storage_dir=SKILLS_DIR)
agent_registry = AgentRegistry(storage_dir=AGENTS_DIR)
workflow_registry = WorkflowRegistry(storage_dir=WORKFLOWS_DIR)
artifact_manager = ArtifactManager(storage_dir=str(ARTIFACTS_DIR))
mcp_manager = MCPClientManager(config_file=MCP_CONFIG_FILE)

node_executor = NodeExecutor(
    agent_registry=agent_registry,
    skill_registry=skill_registry,
    artifact_manager=artifact_manager,
    mcp_manager=mcp_manager,
)
workflow_compiler = WorkflowCompiler(executor=node_executor)
run_manager = RunManager(compiler=workflow_compiler, checkpointer_provider=checkpointer_provider)


def get_checkpointer_provider() -> CheckpointerProvider:
    return checkpointer_provider



def get_skill_registry() -> SkillRegistry:
    return skill_registry


def get_agent_registry() -> AgentRegistry:
    return agent_registry


def get_workflow_registry() -> WorkflowRegistry:
    return workflow_registry


def get_run_manager() -> RunManager:
    return run_manager


git_connector = GitConnector(default_workdir=str(BASE_DIR))
patch_engine = PatchEngine(default_base_dir=str(BASE_DIR))
sandbox_engine = SandboxEngine(artifact_manager=artifact_manager, default_workdir=str(BASE_DIR))
cicd_manager = CICDManager(artifact_manager=artifact_manager)


def get_artifact_manager() -> ArtifactManager:
    return artifact_manager


def get_mcp_manager() -> MCPClientManager:
    return mcp_manager


def get_git_connector() -> GitConnector:
    return git_connector


def get_patch_engine() -> PatchEngine:
    return patch_engine


def get_sandbox_engine() -> SandboxEngine:
    return sandbox_engine


def get_cicd_manager() -> CICDManager:
    return cicd_manager


