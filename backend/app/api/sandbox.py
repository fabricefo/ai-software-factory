"""FastAPI Router for Docker and Subprocess Test Sandbox Execution."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from app.dependencies import get_sandbox_engine
from app.engine.sandbox.engine import SandboxEngine
from app.schemas.sandbox import (
    DockerDaemonStatus,
    SandboxExecutionRequest,
    SandboxExecutionResult,
    TestFramework,
)

router = APIRouter(prefix="/api/sandbox", tags=["Sandbox"])


class PytestRunRequest(BaseModel):
    repo_path: Optional[str] = Field(default=".", description="Path to project or test suite")
    test_files: Optional[List[str]] = Field(default=None, description="Specific test files to run")
    test_command: Optional[str] = Field(default=None, description="Optional command override (e.g. pytest -k test_auth)")
    timeout_seconds: int = Field(default=60, description="Max execution timeout in seconds")
    memory_limit: str = Field(default="512m", description="Docker memory limit quota")
    cpu_limit: float = Field(default=1.0, description="Docker CPU quota limit")
    network_disabled: bool = Field(default=True, description="Strict network isolation")
    use_docker: bool = Field(default=True, description="Execute in Docker if available")
    create_artifact: bool = Field(default=False, description="Persist report as an artifact")
    run_id: Optional[str] = Field(default=None)
    node_id: Optional[str] = Field(default=None)


class NpmTestRunRequest(BaseModel):
    repo_path: Optional[str] = Field(default=".", description="Path to node project")
    test_files: Optional[List[str]] = Field(default=None, description="Specific test files to run")
    test_command: Optional[str] = Field(default=None, description="Optional command override (e.g. npm test -- App.test.tsx)")
    timeout_seconds: int = Field(default=60, description="Max execution timeout in seconds")
    memory_limit: str = Field(default="512m", description="Docker memory limit quota")
    cpu_limit: float = Field(default=1.0, description="Docker CPU quota limit")
    network_disabled: bool = Field(default=True, description="Strict network isolation")
    use_docker: bool = Field(default=True, description="Execute in Docker if available")
    create_artifact: bool = Field(default=False, description="Persist report as an artifact")
    run_id: Optional[str] = Field(default=None)
    node_id: Optional[str] = Field(default=None)


@router.get("/status", response_model=DockerDaemonStatus)
async def get_sandbox_status(
    engine: SandboxEngine = Depends(get_sandbox_engine),
):
    """Checks Docker daemon status, version, and configured execution images."""
    return await engine.get_docker_status()


@router.post("/run", response_model=SandboxExecutionResult)
async def run_test_suite(
    request: SandboxExecutionRequest,
    engine: SandboxEngine = Depends(get_sandbox_engine),
):
    """Executes a test suite inside an isolated Docker container with quotas, timeout, and parsing."""
    try:
        return await engine.execute(request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Sandbox execution failed: {str(e)}")


@router.post("/run-pytest", response_model=SandboxExecutionResult)
async def run_pytest_suite(
    request: PytestRunRequest,
    engine: SandboxEngine = Depends(get_sandbox_engine),
):
    """Convenience endpoint to execute Pytest suites in the Docker sandbox."""
    exec_req = SandboxExecutionRequest(
        framework=TestFramework.PYTEST,
        repo_path=request.repo_path,
        test_command=request.test_command,
        test_files=request.test_files,
        timeout_seconds=request.timeout_seconds,
        memory_limit=request.memory_limit,
        cpu_limit=request.cpu_limit,
        network_disabled=request.network_disabled,
        use_docker=request.use_docker,
        create_artifact=request.create_artifact,
        run_id=request.run_id,
        node_id=request.node_id,
    )
    return await engine.execute(exec_req)


@router.post("/run-npm", response_model=SandboxExecutionResult)
async def run_npm_suite(
    request: NpmTestRunRequest,
    engine: SandboxEngine = Depends(get_sandbox_engine),
):
    """Convenience endpoint to execute npm/jest/vitest test suites in the Docker sandbox."""
    exec_req = SandboxExecutionRequest(
        framework=TestFramework.NPM_TEST,
        repo_path=request.repo_path,
        test_command=request.test_command,
        test_files=request.test_files,
        timeout_seconds=request.timeout_seconds,
        memory_limit=request.memory_limit,
        cpu_limit=request.cpu_limit,
        network_disabled=request.network_disabled,
        use_docker=request.use_docker,
        create_artifact=request.create_artifact,
        run_id=request.run_id,
        node_id=request.node_id,
    )
    return await engine.execute(exec_req)
