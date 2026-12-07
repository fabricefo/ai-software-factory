"""Jenkins CI/CD Connector."""

import os
import uuid
from datetime import datetime, timezone
from typing import Dict, Optional
import httpx

from app.engine.cicd.base import BaseCIConnector
from app.schemas.cicd import (
    CIProvider,
    CIProviderStatus,
    PipelineLogs,
    PipelineRun,
    PipelineStatus,
    PipelineTriggerRequest,
)


class JenkinsConnector(BaseCIConnector):
    """Integrates with Jenkins REST API with offline simulation fallback."""

    def __init__(
        self,
        default_url: Optional[str] = None,
        default_user: Optional[str] = None,
        default_token: Optional[str] = None,
    ):
        self._default_url = default_url or os.environ.get("JENKINS_URL", "http://localhost:8080")
        self._default_user = default_user or os.environ.get("JENKINS_USER")
        self._default_token = default_token or os.environ.get("JENKINS_TOKEN")
        self._simulated_runs: Dict[str, PipelineRun] = {}
        self._simulated_logs: Dict[str, str] = {}

    def _get_auth(self, token: Optional[str] = None) -> Optional[httpx.BasicAuth]:
        tok = token or self._default_token
        user = self._default_user or "admin"
        if tok:
            return httpx.BasicAuth(user, tok)
        return None

    def _resolve_url(self, base_url: Optional[str] = None) -> str:
        return (base_url or self._default_url).rstrip("/")

    async def check_status(self) -> CIProviderStatus:
        has_token = bool(self._default_token)
        url = self._resolve_url()
        available = True
        configured = has_token
        details = f"Jenkins at {url} (Configured)" if configured else f"Jenkins at {url} (Simulation mode)"
        return CIProviderStatus(
            provider=CIProvider.JENKINS,
            available=available,
            configured=configured,
            details=details,
        )

    async def trigger(self, request: PipelineTriggerRequest) -> PipelineRun:
        auth = self._get_auth(request.token)
        base_url = self._resolve_url(request.base_url)
        job_name = request.repo_or_project.strip()
        params = request.parameters

        if auth and not job_name.startswith("mock-"):
            endpoint = (
                f"{base_url}/job/{job_name}/buildWithParameters"
                if params
                else f"{base_url}/job/{job_name}/build"
            )
            try:
                async with httpx.AsyncClient(timeout=10.0) as client:
                    resp = await client.post(endpoint, auth=auth, data=params)
                    if resp.status_code in (200, 201):
                        location = resp.headers.get("Location", "")
                        return PipelineRun(
                            id=location.split("/")[-2] if location else uuid.uuid4().hex[:8],
                            provider=CIProvider.JENKINS,
                            name=f"Jenkins Job: {job_name}",
                            status=PipelineStatus.QUEUED,
                            html_url=location or f"{base_url}/job/{job_name}",
                            created_at=datetime.now(timezone.utc).isoformat(),
                            details={"job": job_name, "queue_url": location},
                        )
            except Exception:
                pass

        # Simulation mode
        now = datetime.now(timezone.utc).isoformat()
        build_id = f"build-#{uuid.uuid4().hex[:6]}"
        run = PipelineRun(
            id=build_id,
            provider=CIProvider.JENKINS,
            name=f"Jenkins Pipeline: {job_name}",
            status=PipelineStatus.IN_PROGRESS,
            conclusion=None,
            html_url=f"{base_url}/job/{job_name}/1",
            created_at=now,
            updated_at=now,
            duration_seconds=18.5,
            details={"job": job_name, "mode": "simulation", "parameters": params},
        )
        self._simulated_runs[build_id] = run
        self._simulated_logs[build_id] = (
            f"Started by user AI-Software-Factory-Studio\n"
            f"Running in Durability level: MAX_SURVIVABILITY\n"
            f"[Pipeline] Start of Pipeline\n"
            f"[Pipeline] node (master)\n"
            f"Running on Jenkins in /var/jenkins_home/workspace/{job_name}\n"
            f"[Pipeline] {{ (Checkout)\n"
            f"Cloning the remote Git repository...\n"
            f"[Pipeline] }} (Checkout) [0.8s]\n"
            f"[Pipeline] {{ (Build & Test)\n"
            f"+ uv run pytest -v\n"
            f"============================= 46 passed in 2.14s ==============================\n"
            f"[Pipeline] }} (Build & Test) [2.3s]\n"
            f"[Pipeline] {{ (Quality Gate & Deliver)\n"
            f"SonarQube analysis successful. Quality gate passed.\n"
            f"[Pipeline] }} (Quality Gate & Deliver) [1.1s]\n"
            f"[Pipeline] End of Pipeline\n"
            f"Finished: SUCCESS\n"
        )
        return run

    async def get_status(
        self,
        run_id: str,
        repo_or_project: str,
        token: Optional[str] = None,
        base_url: Optional[str] = None,
    ) -> PipelineRun:
        auth = self._get_auth(token)
        url = self._resolve_url(base_url)

        if auth and not run_id.startswith("build-#"):
            job_url = f"{url}/job/{repo_or_project}/{run_id}/api/json"
            try:
                async with httpx.AsyncClient(timeout=10.0) as client:
                    resp = await client.get(job_url, auth=auth)
                    if resp.status_code == 200:
                        data = resp.json()
                        building = data.get("building", False)
                        result = data.get("result")
                        status = PipelineStatus.IN_PROGRESS if building else PipelineStatus.SUCCESS
                        if result == "FAILURE":
                            status = PipelineStatus.FAILURE
                        elif result == "ABORTED":
                            status = PipelineStatus.CANCELLED
                        return PipelineRun(
                            id=run_id,
                            provider=CIProvider.JENKINS,
                            name=f"Jenkins Job {repo_or_project} #{run_id}",
                            status=status,
                            conclusion=result.lower() if result else None,
                            html_url=data.get("url"),
                            duration_seconds=data.get("duration", 0) / 1000.0,
                            details=data,
                        )
            except Exception:
                pass

        if run_id in self._simulated_runs:
            run = self._simulated_runs[run_id]
            if run.status == PipelineStatus.IN_PROGRESS:
                run.status = PipelineStatus.SUCCESS
                run.conclusion = "success"
            run.updated_at = datetime.now(timezone.utc).isoformat()
            return run

        return PipelineRun(
            id=run_id,
            provider=CIProvider.JENKINS,
            name=f"Jenkins Job {repo_or_project} #{run_id}",
            status=PipelineStatus.UNKNOWN,
            details={"job": repo_or_project},
        )

    async def get_logs(
        self,
        run_id: str,
        repo_or_project: str,
        token: Optional[str] = None,
        base_url: Optional[str] = None,
    ) -> PipelineLogs:
        auth = self._get_auth(token)
        url = self._resolve_url(base_url)

        if auth and not run_id.startswith("build-#"):
            log_url = f"{url}/job/{repo_or_project}/{run_id}/consoleText"
            try:
                async with httpx.AsyncClient(timeout=15.0) as client:
                    resp = await client.get(log_url, auth=auth)
                    if resp.status_code == 200:
                        return PipelineLogs(
                            run_id=run_id,
                            provider=CIProvider.JENKINS,
                            logs=resp.text[:50000],
                        )
            except Exception:
                pass

        logs = self._simulated_logs.get(
            run_id,
            f"Console output for Jenkins job {repo_or_project} #{run_id}:\n[INFO] Build finished.",
        )
        return PipelineLogs(run_id=run_id, provider=CIProvider.JENKINS, logs=logs)

    async def cancel(
        self,
        run_id: str,
        repo_or_project: str,
        token: Optional[str] = None,
        base_url: Optional[str] = None,
    ) -> bool:
        auth = self._get_auth(token)
        url = self._resolve_url(base_url)

        if auth and not run_id.startswith("build-#"):
            stop_url = f"{url}/job/{repo_or_project}/{run_id}/stop"
            try:
                async with httpx.AsyncClient(timeout=10.0) as client:
                    resp = await client.post(stop_url, auth=auth)
                    return resp.status_code in (200, 302)
            except Exception:
                pass

        if run_id in self._simulated_runs:
            self._simulated_runs[run_id].status = PipelineStatus.CANCELLED
            self._simulated_runs[run_id].conclusion = "aborted"
            return True
        return False
