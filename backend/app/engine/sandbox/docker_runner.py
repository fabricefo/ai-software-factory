"""Docker execution runner for isolated container test sandboxes."""

import asyncio
import os
import shutil
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


class DockerSandboxRunner:
    """Executes test commands in isolated, ephemeral Docker containers with quotas and timeouts."""

    DEFAULT_DOCKER_IMAGES = {
        "pytest": "ai-software-factory-backend:latest",
        "npm_test": "node:20-slim",
        "jest": "node:20-slim",
        "vitest": "node:20-slim",
        "custom": "ubuntu:22.04",
    }

    def __init__(self, default_workdir: Optional[str] = None):
        self.default_workdir = Path(default_workdir or os.getcwd()).resolve()

    async def check_docker_available(self) -> Tuple[bool, Optional[str], Optional[str]]:
        """
        Verifies if Docker CLI and daemon are accessible.
        Returns (is_available, version_string, error_message)
        """
        docker_bin = shutil.which("docker")
        if not docker_bin:
            return False, None, "Docker binary not found in PATH"

        try:
            proc = await asyncio.create_subprocess_exec(
                "docker",
                "version",
                "--format",
                "{{.Server.Version}}",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=5.0)
            if proc.returncode == 0:
                version = stdout.decode().strip() or "available"
                return True, version, None
            else:
                err = stderr.decode().strip() or "Docker daemon unreachable"
                return False, None, err
        except Exception as e:
            return False, None, str(e)

    def build_docker_args(
        self,
        container_name: str,
        image: str,
        host_repo_path: Path,
        command_args: List[str],
        memory_limit: str = "512m",
        cpu_limit: float = 1.0,
        pids_limit: int = 100,
        network_disabled: bool = True,
        env_vars: Optional[Dict[str, str]] = None,
        read_only_mount: bool = True,
    ) -> List[str]:
        """Constructs secure arguments for docker run command."""
        mount_mode = "ro" if read_only_mount else "rw"
        args = [
            "run",
            "--rm",
            "--name",
            container_name,
            "-v",
            f"{host_repo_path}:/workspace:{mount_mode}",
            "-w",
            "/workspace",
            f"--memory={memory_limit}",
            f"--cpus={cpu_limit}",
            f"--pids-limit={pids_limit}",
        ]

        if network_disabled:
            args.append("--network=none")

        if env_vars:
            for k, v in env_vars.items():
                args.extend(["-e", f"{k}={v}"])

        args.append(image)
        args.extend(command_args)
        return args

    async def run(
        self,
        image: str,
        repo_path: str,
        command: List[str],
        memory_limit: str = "512m",
        cpu_limit: float = 1.0,
        pids_limit: int = 100,
        timeout_seconds: int = 60,
        network_disabled: bool = True,
        env_vars: Optional[Dict[str, str]] = None,
        read_only_mount: bool = True,
    ) -> Dict[str, Any]:
        """
        Spawns an ephemeral Docker container and monitors execution within timeout and resource limits.
        """
        host_path = Path(repo_path).resolve()
        if not host_path.exists():
            return {
                "exit_code": 1,
                "stdout": "",
                "stderr": f"Directory not found: {repo_path}",
                "duration_seconds": 0.0,
                "timed_out": False,
                "container_id": None,
            }

        container_name = f"factory-sandbox-{uuid.uuid4().hex[:10]}"
        docker_args = self.build_docker_args(
            container_name=container_name,
            image=image,
            host_repo_path=host_path,
            command_args=command,
            memory_limit=memory_limit,
            cpu_limit=cpu_limit,
            pids_limit=pids_limit,
            network_disabled=network_disabled,
            env_vars=env_vars,
            read_only_mount=read_only_mount,
        )

        start_time = time.time()
        timed_out = False
        stdout_text = ""
        stderr_text = ""
        exit_code = 1

        try:
            proc = await asyncio.create_subprocess_exec(
                "docker",
                *docker_args,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )

            try:
                out_bytes, err_bytes = await asyncio.wait_for(
                    proc.communicate(),
                    timeout=float(timeout_seconds),
                )
                stdout_text = out_bytes.decode(errors="replace")
                stderr_text = err_bytes.decode(errors="replace")
                exit_code = proc.returncode if proc.returncode is not None else 1
            except asyncio.TimeoutError:
                timed_out = True
                stderr_text = f"Execution exceeded timeout limit of {timeout_seconds}s. Container killed."
                # Clean up the running container immediately
                try:
                    kill_proc = await asyncio.create_subprocess_exec(
                        "docker", "rm", "-f", container_name,
                        stdout=asyncio.subprocess.DEVNULL,
                        stderr=asyncio.subprocess.DEVNULL,
                    )
                    await asyncio.wait_for(kill_proc.communicate(), timeout=5.0)
                except Exception:
                    pass
                exit_code = 124  # Standard timeout exit code

        except Exception as exc:
            stderr_text = f"Docker invocation failed: {exc}"
            exit_code = 1
        finally:
            duration = round(time.time() - start_time, 3)

        return {
            "exit_code": exit_code,
            "stdout": stdout_text,
            "stderr": stderr_text,
            "duration_seconds": duration,
            "timed_out": timed_out,
            "container_id": container_name,
        }
