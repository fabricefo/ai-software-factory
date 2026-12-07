"""Schemas for Docker and Subprocess Test Sandbox Execution."""

from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class TestFramework(str, Enum):
    __test__ = False
    PYTEST = "pytest"
    NPM_TEST = "npm_test"
    JEST = "jest"
    VITEST = "vitest"
    CUSTOM = "custom"


class TestStatus(str, Enum):
    __test__ = False
    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"
    ERROR = "error"


class TestCaseResult(BaseModel):
    __test__ = False
    name: str = Field(description="Name or identifier of the test case")
    file_path: Optional[str] = Field(default=None, description="Path to the test file")
    classname: Optional[str] = Field(default=None, description="Test class or suite name")
    status: TestStatus = Field(default=TestStatus.PASSED, description="Execution outcome")
    duration_seconds: float = Field(default=0.0, description="Test duration in seconds")
    error_message: Optional[str] = Field(default=None, description="Failure or error traceback")


class ResourceLimits(BaseModel):
    memory_limit: str = Field(default="512m", description="Docker memory limit (e.g. 512m, 1g)")
    cpu_limit: float = Field(default=1.0, description="CPU quota limit (e.g. 1.0 = 1 CPU)")
    pids_limit: int = Field(default=100, description="Max allowed processes inside sandbox")
    timeout_seconds: int = Field(default=60, description="Max execution timeout in seconds")
    network_disabled: bool = Field(default=True, description="Enforce --network none isolation")


class SandboxExecutionRequest(BaseModel):
    framework: TestFramework = Field(default=TestFramework.PYTEST, description="Target test framework")
    repo_path: Optional[str] = Field(default=".", description="Target repo or directory to run tests in")
    test_command: Optional[str] = Field(default=None, description="Custom test command override")
    test_files: Optional[List[str]] = Field(default=None, description="Subset of test files to run")
    docker_image: Optional[str] = Field(default=None, description="Custom Docker image")
    timeout_seconds: int = Field(default=60, description="Execution timeout limit in seconds")
    memory_limit: str = Field(default="512m", description="Memory limit quota (e.g. 512m, 1g)")
    cpu_limit: float = Field(default=1.0, description="CPU quota limit")
    pids_limit: int = Field(default=100, description="Process count quota limit")
    network_disabled: bool = Field(default=True, description="Strict network isolation")
    env_vars: Dict[str, str] = Field(default_factory=dict, description="Environment variables")
    use_docker: bool = Field(default=True, description="Use Docker container; fallbacks to local subprocess if unavailable")
    create_artifact: bool = Field(default=False, description="Persist test report as a factory artifact")
    run_id: Optional[str] = Field(default=None, description="Associated workflow run ID")
    node_id: Optional[str] = Field(default=None, description="Associated workflow node ID")


class SandboxExecutionResult(BaseModel):
    success: bool = Field(description="True if all tests passed and exit code is 0")
    framework: TestFramework = Field(description="Framework executed")
    exit_code: int = Field(description="Process exit code")
    duration_seconds: float = Field(description="Total execution time in seconds")
    total_tests: int = Field(default=0, description="Total tests discovered/run")
    passed_count: int = Field(default=0, description="Count of passed tests")
    failed_count: int = Field(default=0, description="Count of failed tests")
    skipped_count: int = Field(default=0, description="Count of skipped tests")
    error_count: int = Field(default=0, description="Count of error/broken tests")
    test_cases: List[TestCaseResult] = Field(default_factory=list, description="Parsed individual test cases")
    stdout: str = Field(default="", description="Captured stdout")
    stderr: str = Field(default="", description="Captured stderr")
    timed_out: bool = Field(default=False, description="True if run was halted due to timeout")
    memory_limit: str = Field(default="512m", description="Memory quota applied")
    cpu_limit: float = Field(default=1.0, description="CPU quota applied")
    executed_in_docker: bool = Field(default=False, description="True if executed inside Docker")
    container_id: Optional[str] = Field(default=None, description="Ephemeral container ID or name")
    artifact_id: Optional[str] = Field(default=None, description="ID of generated test report artifact")
    details: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class DockerDaemonStatus(BaseModel):
    available: bool = Field(description="True if Docker daemon is accessible")
    version: Optional[str] = Field(default=None, description="Docker engine version")
    images: List[str] = Field(default_factory=list, description="Locally available Docker images")
    default_images: Dict[str, str] = Field(default_factory=dict, description="Configured default images per framework")
    error: Optional[str] = Field(default=None, description="Error message if Docker is unavailable")
