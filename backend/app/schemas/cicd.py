"""Pydantic schemas for CI/CD connectors (GitHub Actions, Jenkins, SonarQube)."""

from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class CIProvider(str, Enum):
    GITHUB_ACTIONS = "github_actions"
    JENKINS = "jenkins"
    SONARQUBE = "sonarqube"


class PipelineStatus(str, Enum):
    QUEUED = "queued"
    IN_PROGRESS = "in_progress"
    SUCCESS = "success"
    FAILURE = "failure"
    CANCELLED = "cancelled"
    UNKNOWN = "unknown"


class PipelineTriggerRequest(BaseModel):
    provider: CIProvider = Field(default=CIProvider.GITHUB_ACTIONS, description="Target CI/CD provider")
    repo_or_project: str = Field(description="Repository (e.g. 'owner/repo'), Jenkins Job name, or SonarQube project key")
    ref_or_branch: str = Field(default="main", description="Target Git ref, tag or branch")
    workflow_or_job: Optional[str] = Field(default=None, description="GitHub Actions workflow file (e.g. 'ci.yml') or Jenkins pipeline name")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Custom parameters or workflow dispatch inputs")
    token: Optional[str] = Field(default=None, description="Optional API token (defaults to environment credentials if unset)")
    base_url: Optional[str] = Field(default=None, description="Custom base URL for on-premise Jenkins or SonarQube instance")
    run_id: Optional[str] = Field(default=None, description="Optional run ID from SDLC orchestrator")
    create_artifact: bool = Field(default=True, description="Whether to persist the result in ArtifactManager")


class PipelineRun(BaseModel):
    id: str = Field(description="Unique identifier of the pipeline run")
    provider: CIProvider = Field(description="CI/CD Provider")
    name: str = Field(description="Name or title of the pipeline / job")
    status: PipelineStatus = Field(description="Current status of the pipeline")
    conclusion: Optional[str] = Field(default=None, description="Final outcome or conclusion")
    html_url: Optional[str] = Field(default=None, description="Web URL to view the run on GitHub/Jenkins/SonarQube")
    created_at: Optional[str] = Field(default=None, description="ISO timestamp of start or creation")
    updated_at: Optional[str] = Field(default=None, description="ISO timestamp of last update")
    duration_seconds: Optional[float] = Field(default=None, description="Execution duration in seconds")
    details: Dict[str, Any] = Field(default_factory=dict, description="Raw metadata from the provider")


class PipelineLogs(BaseModel):
    run_id: str = Field(description="Pipeline run identifier")
    provider: CIProvider = Field(description="CI/CD Provider")
    logs: str = Field(description="Plain text or console log output")


class SonarMetric(BaseModel):
    metric: str = Field(description="Metric identifier, e.g. 'coverage', 'bugs', 'vulnerabilities'")
    value: str = Field(description="Metric measured value")
    status: Optional[str] = Field(default=None, description="Status for this metric threshold (OK, ERROR)")


class SonarQubeQualityGate(BaseModel):
    project_key: str = Field(description="SonarQube project key")
    status: str = Field(description="Overall status, e.g. OK, ERROR")
    passed: bool = Field(description="Whether the quality gate is satisfied")
    metrics: List[SonarMetric] = Field(default_factory=list, description="Extracted code quality metrics")
    url: Optional[str] = Field(default=None, description="SonarQube project overview URL")
    details: Dict[str, Any] = Field(default_factory=dict, description="Raw details from SonarQube API")


class CIProviderStatus(BaseModel):
    provider: CIProvider = Field(description="CI/CD Provider")
    available: bool = Field(description="Whether provider can be reached or simulated")
    configured: bool = Field(description="Whether access credentials or environment variables are present")
    details: Optional[str] = Field(default=None, description="Diagnostic notes or versions")
