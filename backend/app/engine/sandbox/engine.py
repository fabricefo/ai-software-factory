"""Sandbox engine coordinating isolated Docker test execution, parsing, and artifact persistence."""

import os
import shlex
from typing import Any, Dict, List, Optional

from app.engine.artifact_manager import ArtifactManager
from app.engine.sandbox.docker_runner import DockerSandboxRunner
from app.engine.sandbox.local_runner import LocalSandboxRunner
from app.engine.sandbox.parsers import NpmTestOutputParser, PytestOutputParser
from app.schemas.artifact import ArtifactType
from app.schemas.sandbox import (
    DockerDaemonStatus,
    SandboxExecutionRequest,
    SandboxExecutionResult,
    TestFramework,
)


class SandboxEngine:
    """High-level facade for executing tests in isolated Docker containers with quotas and metrics."""

    def __init__(
        self,
        artifact_manager: Optional[ArtifactManager] = None,
        default_workdir: Optional[str] = None,
    ):
        self.artifact_manager = artifact_manager
        self.default_workdir = default_workdir or os.getcwd()
        self.docker_runner = DockerSandboxRunner(default_workdir=self.default_workdir)
        self.local_runner = LocalSandboxRunner(default_workdir=self.default_workdir)

    async def get_docker_status(self) -> DockerDaemonStatus:
        """Inspects Docker availability and returns status and configured default images."""
        available, version, err = await self.docker_runner.check_docker_available()
        return DockerDaemonStatus(
            available=available,
            version=version,
            default_images=self.docker_runner.DEFAULT_DOCKER_IMAGES,
            error=err,
        )

    def _resolve_command_args(
        self,
        framework: TestFramework,
        custom_command: Optional[str],
        test_files: Optional[List[str]],
    ) -> List[str]:
        """Resolves executable CLI arguments according to framework and file filters."""
        if custom_command:
            args = shlex.split(custom_command)
        elif framework == TestFramework.PYTEST:
            args = ["pytest", "-v"]
        elif framework in (TestFramework.NPM_TEST, TestFramework.VITEST):
            args = ["npm", "test"]
        elif framework == TestFramework.JEST:
            args = ["npx", "jest"]
        else:
            args = ["echo", "No test command specified"]

        if test_files:
            args.extend(test_files)

        return args

    def _resolve_docker_image(self, framework: TestFramework, custom_image: Optional[str]) -> str:
        """Selects appropriate container image."""
        if custom_image:
            return custom_image
        fw_key = framework.value if hasattr(framework, "value") else str(framework)
        return self.docker_runner.DEFAULT_DOCKER_IMAGES.get(fw_key, "python:3.12-slim")

    async def execute(self, request: SandboxExecutionRequest) -> SandboxExecutionResult:
        """Executes test suite with strict timeouts, resource quotas, and output parsing."""
        target_dir = request.repo_path or self.default_workdir
        command_args = self._resolve_command_args(
            framework=request.framework,
            custom_command=request.test_command,
            test_files=request.test_files,
        )

        docker_available = False
        if request.use_docker:
            docker_available, _, _ = await self.docker_runner.check_docker_available()

        executed_in_docker = False
        raw_result: Dict[str, Any] = {}

        if request.use_docker and docker_available:
            image = self._resolve_docker_image(request.framework, request.docker_image)
            raw_result = await self.docker_runner.run(
                image=image,
                repo_path=target_dir,
                command=command_args,
                memory_limit=request.memory_limit,
                cpu_limit=request.cpu_limit,
                pids_limit=request.pids_limit,
                timeout_seconds=request.timeout_seconds,
                network_disabled=request.network_disabled,
                env_vars=request.env_vars,
            )
            executed_in_docker = True
        else:
            fallback_reason = "Docker disabled by request" if not request.use_docker else "Docker daemon unavailable"
            raw_result = await self.local_runner.run(
                repo_path=target_dir,
                command=command_args,
                timeout_seconds=request.timeout_seconds,
                env_vars=request.env_vars,
            )
            raw_result["fallback_reason"] = fallback_reason

        # Parse test metrics from stdout/stderr
        stdout = raw_result.get("stdout", "")
        stderr = raw_result.get("stderr", "")

        if request.framework == TestFramework.PYTEST:
            total, passed, failed, skipped, errors, test_cases = PytestOutputParser.parse(stdout, stderr)
        elif request.framework in (TestFramework.NPM_TEST, TestFramework.JEST, TestFramework.VITEST):
            total, passed, failed, skipped, errors, test_cases = NpmTestOutputParser.parse(stdout, stderr)
        else:
            test_cases = []
            passed = 1 if raw_result.get("exit_code") == 0 else 0
            failed = 0 if raw_result.get("exit_code") == 0 else 1
            skipped = 0
            errors = 0
            total = 1

        exit_code = raw_result.get("exit_code", 1)
        timed_out = raw_result.get("timed_out", False)
        success = (exit_code == 0) and (failed == 0) and (errors == 0) and (not timed_out)

        artifact_id = None
        if request.create_artifact and self.artifact_manager:
            try:
                run_id = request.run_id or "run-sandbox"
                node_id = request.node_id or "node-test-runner"
                artifact = self.artifact_manager.create_artifact(
                    run_id=run_id,
                    node_id=node_id,
                    name=f"test_report_{request.framework.value}.json",
                    artifact_type=ArtifactType.TEST_REPORT,
                    content={
                        "framework": request.framework.value,
                        "success": success,
                        "exit_code": exit_code,
                        "duration_seconds": raw_result.get("duration_seconds", 0.0),
                        "total_tests": total,
                        "passed_count": passed,
                        "failed_count": failed,
                        "skipped_count": skipped,
                        "error_count": errors,
                        "timed_out": timed_out,
                        "executed_in_docker": executed_in_docker,
                        "test_cases": [tc.model_dump() for tc in test_cases],
                    },
                )
                artifact_id = artifact.id
            except Exception as e:
                raw_result["artifact_error"] = str(e)

        return SandboxExecutionResult(
            success=success,
            framework=request.framework,
            exit_code=exit_code,
            duration_seconds=raw_result.get("duration_seconds", 0.0),
            total_tests=total,
            passed_count=passed,
            failed_count=failed,
            skipped_count=skipped,
            error_count=errors,
            test_cases=test_cases,
            stdout=stdout,
            stderr=stderr,
            timed_out=timed_out,
            memory_limit=request.memory_limit,
            cpu_limit=request.cpu_limit,
            executed_in_docker=executed_in_docker,
            container_id=raw_result.get("container_id"),
            artifact_id=artifact_id,
            details={
                "command": " ".join(command_args),
                "fallback_reason": raw_result.get("fallback_reason"),
            },
        )
