"""Abstract base connector for CI/CD systems."""

from abc import ABC, abstractmethod
from typing import Optional
from app.schemas.cicd import PipelineRun, PipelineLogs, PipelineTriggerRequest, CIProviderStatus


class BaseCIConnector(ABC):
    """Abstract interface implemented by all CI/CD providers."""

    @abstractmethod
    async def check_status(self) -> CIProviderStatus:
        """Returns the readiness and configuration status of this provider."""
        pass

    @abstractmethod
    async def trigger(self, request: PipelineTriggerRequest) -> PipelineRun:
        """Triggers a pipeline run or job."""
        pass

    @abstractmethod
    async def get_status(
        self,
        run_id: str,
        repo_or_project: str,
        token: Optional[str] = None,
        base_url: Optional[str] = None,
    ) -> PipelineRun:
        """Fetches the latest status and conclusion for a run."""
        pass

    @abstractmethod
    async def get_logs(
        self,
        run_id: str,
        repo_or_project: str,
        token: Optional[str] = None,
        base_url: Optional[str] = None,
    ) -> PipelineLogs:
        """Fetches the execution logs for a run."""
        pass

    @abstractmethod
    async def cancel(
        self,
        run_id: str,
        repo_or_project: str,
        token: Optional[str] = None,
        base_url: Optional[str] = None,
    ) -> bool:
        """Cancels an in-progress pipeline run."""
        pass
