"""Unified CI/CD Manager orchestrating GitHub Actions, Jenkins, and SonarQube."""

from typing import List, Optional

from app.engine.artifact_manager import ArtifactManager
from app.engine.cicd.github_actions import GitHubActionsConnector
from app.engine.cicd.jenkins import JenkinsConnector
from app.engine.cicd.sonarqube import SonarQubeConnector
from app.schemas.artifact import ArtifactType
from app.schemas.cicd import (
    CIProvider,
    CIProviderStatus,
    PipelineLogs,
    PipelineRun,
    PipelineTriggerRequest,
    SonarQubeQualityGate,
)


class CICDManager:
    """Orchestrator for CI/CD operations across GitHub Actions, Jenkins, and SonarQube."""

    def __init__(
        self,
        artifact_manager: Optional[ArtifactManager] = None,
        github_connector: Optional[GitHubActionsConnector] = None,
        jenkins_connector: Optional[JenkinsConnector] = None,
        sonarqube_connector: Optional[SonarQubeConnector] = None,
    ):
        self.artifact_manager = artifact_manager or ArtifactManager()
        self.github = github_connector or GitHubActionsConnector()
        self.jenkins = jenkins_connector or JenkinsConnector()
        self.sonarqube = sonarqube_connector or SonarQubeConnector()

    async def get_providers_status(self) -> List[CIProviderStatus]:
        """Returns readiness status for all supported CI/CD providers."""
        return [
            await self.github.check_status(),
            await self.jenkins.check_status(),
            await self.sonarqube.check_status(),
        ]

    async def trigger_pipeline(self, request: PipelineTriggerRequest) -> PipelineRun:
        """Triggers a pipeline run on the designated provider."""
        if request.provider == CIProvider.GITHUB_ACTIONS:
            run = await self.github.trigger(request)
        elif request.provider == CIProvider.JENKINS:
            run = await self.jenkins.trigger(request)
        else:
            raise ValueError(f"Provider {request.provider} does not support direct pipeline triggers")

        # Persist as artifact if requested and run_id provided
        if request.create_artifact and request.run_id:
            self.artifact_manager.create_artifact(
                run_id=request.run_id,
                node_id="ci_cd_trigger",
                name=f"pipeline-{request.provider.value}-{run.id}.json",
                artifact_type=ArtifactType.DEPLOYMENT_MANIFEST,
                content=run.model_dump(),
            )

        return run

    async def get_pipeline_status(
        self,
        provider: CIProvider,
        run_id: str,
        repo_or_project: str,
        token: Optional[str] = None,
        base_url: Optional[str] = None,
    ) -> PipelineRun:
        """Queries status of an existing pipeline run."""
        if provider == CIProvider.GITHUB_ACTIONS:
            return await self.github.get_status(run_id, repo_or_project, token, base_url)
        elif provider == CIProvider.JENKINS:
            return await self.jenkins.get_status(run_id, repo_or_project, token, base_url)
        else:
            raise ValueError(f"Provider {provider} does not support status inspection via this endpoint")

    async def get_pipeline_logs(
        self,
        provider: CIProvider,
        run_id: str,
        repo_or_project: str,
        token: Optional[str] = None,
        base_url: Optional[str] = None,
    ) -> PipelineLogs:
        """Retrieves raw execution logs for a pipeline run."""
        if provider == CIProvider.GITHUB_ACTIONS:
            return await self.github.get_logs(run_id, repo_or_project, token, base_url)
        elif provider == CIProvider.JENKINS:
            return await self.jenkins.get_logs(run_id, repo_or_project, token, base_url)
        else:
            raise ValueError(f"Provider {provider} does not provide raw build logs")

    async def cancel_pipeline(
        self,
        provider: CIProvider,
        run_id: str,
        repo_or_project: str,
        token: Optional[str] = None,
        base_url: Optional[str] = None,
    ) -> bool:
        """Cancels an active pipeline run."""
        if provider == CIProvider.GITHUB_ACTIONS:
            return await self.github.cancel(run_id, repo_or_project, token, base_url)
        elif provider == CIProvider.JENKINS:
            return await self.jenkins.cancel(run_id, repo_or_project, token, base_url)
        else:
            raise ValueError(f"Provider {provider} cannot cancel runs")

    async def get_sonarqube_quality_gate(
        self,
        project_key: str,
        token: Optional[str] = None,
        base_url: Optional[str] = None,
        run_id: Optional[str] = None,
        create_artifact: bool = True,
    ) -> SonarQubeQualityGate:
        """Queries SonarQube Quality Gate status and code quality metrics."""
        qg = await self.sonarqube.get_quality_gate(project_key, token, base_url)

        if create_artifact and run_id:
            self.artifact_manager.create_artifact(
                run_id=run_id,
                node_id="sonarqube_quality_gate",
                name=f"sonarqube-qg-{project_key}.json",
                artifact_type=ArtifactType.SECURITY_REPORT,
                content=qg.model_dump(),
            )

        return qg
