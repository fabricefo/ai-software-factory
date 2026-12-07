"""Comprehensive tests for Docker Sandbox Runner, parsers, and API endpoints."""

import pytest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient

from app.main import app
from app.schemas.sandbox import TestFramework, TestStatus, SandboxExecutionRequest
from app.engine.sandbox.parsers import PytestOutputParser, NpmTestOutputParser
from app.engine.sandbox.docker_runner import DockerSandboxRunner
from app.engine.sandbox.local_runner import LocalSandboxRunner
from app.engine.sandbox.engine import SandboxEngine
from app.engine.artifact_manager import ArtifactManager

client = TestClient(app)


def test_pytest_parser_success():
    sample_stdout = """
============================= test session starts ==============================
rootdir: /workspace
collected 3 items

tests/test_auth.py::test_login PASSED                                    [ 33%]
tests/test_auth.py::test_logout PASSED                                   [ 66%]
tests/test_user.py::test_profile_read PASSED                             [100%]

============================== 3 passed in 0.42s ===============================
"""
    total, passed, failed, skipped, errors, test_cases = PytestOutputParser.parse(sample_stdout)
    assert total == 3
    assert passed == 3
    assert failed == 0
    assert len(test_cases) == 3
    assert test_cases[0].name == "test_login"
    assert test_cases[0].status == TestStatus.PASSED


def test_pytest_parser_failures_and_errors():
    sample_output = """
tests/test_calc.py::test_add PASSED                                      [ 33%]
tests/test_calc.py::test_divide_by_zero FAILED                           [ 66%]
tests/test_calc.py::test_skipped_case SKIPPED                            [100%]

=================================== FAILURES ===================================
_____________________________ test_divide_by_zero _____________________________
    def test_divide_by_zero():
>       raise ZeroDivisionError("division by zero")
E       ZeroDivisionError: division by zero
tests/test_calc.py:10: ZeroDivisionError
=========================== short test summary info ============================
FAILED tests/test_calc.py::test_divide_by_zero - ZeroDivisionError
=================== 1 failed, 1 passed, 1 skipped in 0.15s ====================
"""
    total, passed, failed, skipped, errors, test_cases = PytestOutputParser.parse(sample_output)
    assert total == 3
    assert passed == 1
    assert failed == 1
    assert skipped == 1
    assert len(test_cases) == 3
    failed_test = next(t for t in test_cases if t.name == "test_divide_by_zero")
    assert failed_test.status == TestStatus.FAILED
    assert failed_test.error_message is not None
    assert "ZeroDivisionError" in failed_test.error_message


def test_npm_parser_jest_output():
    sample_output = """
 PASS  src/components/Button.test.tsx
  ✓ renders button with label (14 ms)
  ✓ handles click event (25 ms)
 FAIL  src/components/Modal.test.tsx
  ✕ closes on escape key (30 ms)

Test Suites: 1 failed, 1 passed, 2 total
Tests:       1 failed, 2 passed, 3 total
Snapshots:   0 total
Time:        1.25 s
"""
    total, passed, failed, skipped, errors, test_cases = NpmTestOutputParser.parse(sample_output)
    assert total == 3
    assert passed == 2
    assert failed == 1
    assert len(test_cases) == 3
    assert test_cases[0].name == "renders button with label"
    assert test_cases[0].status == TestStatus.PASSED
    assert test_cases[0].duration_seconds == 0.014
    assert test_cases[2].status == TestStatus.FAILED


def test_docker_runner_build_args(tmp_path):
    runner = DockerSandboxRunner(default_workdir=str(tmp_path))
    args = runner.build_docker_args(
        container_name="test-sandbox-123",
        image="python:3.12-slim",
        host_repo_path=tmp_path,
        command_args=["pytest", "-v"],
        memory_limit="256m",
        cpu_limit=0.5,
        pids_limit=50,
        network_disabled=True,
        env_vars={"ENV_TEST": "1"},
        read_only_mount=True,
    )
    assert "run" in args
    assert "--rm" in args
    assert "--network=none" in args
    assert "--memory=256m" in args
    assert "--cpus=0.5" in args
    assert "--pids-limit=50" in args
    assert f"{tmp_path}:/workspace:ro" in args
    assert "-e" in args
    assert "ENV_TEST=1" in args
    assert "python:3.12-slim" in args
    assert args[-2:] == ["pytest", "-v"]


@pytest.mark.asyncio
async def test_local_runner_command_execution(tmp_path):
    runner = LocalSandboxRunner(default_workdir=str(tmp_path))
    res = await runner.run(
        repo_path=str(tmp_path),
        command=["python3", "-c", "print('hello from sandbox')"],
        timeout_seconds=5,
    )
    assert res["exit_code"] == 0
    assert "hello from sandbox" in res["stdout"]
    assert not res["timed_out"]


@pytest.mark.asyncio
async def test_local_runner_timeout(tmp_path):
    runner = LocalSandboxRunner(default_workdir=str(tmp_path))
    res = await runner.run(
        repo_path=str(tmp_path),
        command=["python3", "-c", "import time; time.sleep(10)"],
        timeout_seconds=1,
    )
    assert res["timed_out"] is True
    assert res["exit_code"] == 124


@pytest.mark.asyncio
async def test_sandbox_engine_fallback_and_artifact(tmp_path):
    artifact_mgr = ArtifactManager(storage_dir=str(tmp_path / "artifacts"))
    engine = SandboxEngine(artifact_manager=artifact_mgr, default_workdir=str(tmp_path))

    # Test file that prints pytest format output
    req = SandboxExecutionRequest(
        framework=TestFramework.PYTEST,
        repo_path=str(tmp_path),
        test_command="python3 -c \"print('tests/test_unit.py::test_one PASSED\\n1 passed in 0.01s')\"",
        use_docker=False,
        create_artifact=True,
        run_id="run-test-01",
    )

    result = await engine.execute(req)
    assert result.success is True
    assert result.passed_count == 1
    assert result.total_tests == 1
    assert result.executed_in_docker is False
    assert result.artifact_id is not None

    artifact = artifact_mgr.get_artifact(req.run_id, result.artifact_id)
    assert artifact is not None
    assert artifact.content["passed_count"] == 1


def test_api_sandbox_status():
    response = client.get("/api/sandbox/status")
    assert response.status_code == 200
    data = response.json()
    assert "available" in data
    assert "default_images" in data
    assert "pytest" in data["default_images"]


def test_api_sandbox_run_pytest_mocked():
    payload = {
        "repo_path": ".",
        "test_command": "python3 -c \"print('tests/test_sample.py::test_api PASSED\\n1 passed in 0.01s')\"",
        "timeout_seconds": 10,
        "use_docker": False,
        "create_artifact": False,
    }
    response = client.post("/api/sandbox/run-pytest", json=payload)
    assert response.status_code == 200
    res = response.json()
    assert res["success"] is True
    assert res["passed_count"] == 1
    assert res["framework"] == "pytest"


def test_api_sandbox_run_npm_mocked():
    payload = {
        "repo_path": ".",
        "test_command": "python3 -c \"print('  ✓ test button (5 ms)\\nTests: 1 passed, 1 total')\"",
        "timeout_seconds": 10,
        "use_docker": False,
        "create_artifact": False,
    }
    response = client.post("/api/sandbox/run-npm", json=payload)
    assert response.status_code == 200
    res = response.json()
    assert res["success"] is True
    assert res["passed_count"] == 1
    assert res["framework"] == "npm_test"
