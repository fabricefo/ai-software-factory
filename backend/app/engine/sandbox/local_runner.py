"""Local subprocess test runner for fallback when Docker daemon is not active."""

import asyncio
import os
import time
from pathlib import Path
from typing import Any, Dict, List, Optional


class LocalSandboxRunner:
    """Executes test commands in a controlled local subprocess."""

    def __init__(self, default_workdir: Optional[str] = None):
        self.default_workdir = Path(default_workdir or os.getcwd()).resolve()

    async def run(
        self,
        repo_path: str,
        command: List[str],
        timeout_seconds: int = 60,
        env_vars: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        target_path = Path(repo_path).resolve()
        if not target_path.exists():
            return {
                "exit_code": 1,
                "stdout": "",
                "stderr": f"Directory not found: {repo_path}",
                "duration_seconds": 0.0,
                "timed_out": False,
                "container_id": None,
            }

        cmd_env = os.environ.copy()
        if env_vars:
            cmd_env.update(env_vars)

        start_time = time.time()
        timed_out = False
        stdout_text = ""
        stderr_text = ""
        exit_code = 1

        try:
            proc = await asyncio.create_subprocess_exec(
                *command,
                cwd=str(target_path),
                env=cmd_env,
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
                stderr_text = f"Subprocess timed out after {timeout_seconds}s."
                try:
                    proc.kill()
                    await proc.wait()
                except Exception:
                    pass
                exit_code = 124

        except Exception as exc:
            stderr_text = f"Local runner execution error: {exc}"
            exit_code = 1
        finally:
            duration = round(time.time() - start_time, 3)

        return {
            "exit_code": exit_code,
            "stdout": stdout_text,
            "stderr": stderr_text,
            "duration_seconds": duration,
            "timed_out": timed_out,
            "container_id": None,
        }
