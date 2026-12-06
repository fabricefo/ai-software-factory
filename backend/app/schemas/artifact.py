"""Artifact schemas for storing and serving software factory deliverables."""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class ArtifactType(str, Enum):
    SPECIFICATION = "specification"
    ARCHITECTURE = "architecture"
    TECH_PLAN = "tech_plan"
    CODE_DIFF = "code_diff"
    TEST_REPORT = "test_report"
    SECURITY_REPORT = "security_report"
    DEPLOYMENT_MANIFEST = "deployment_manifest"
    GENERIC = "generic"


class ArtifactMetadata(BaseModel):
    id: str = Field(description="Unique artifact ID, e.g. art-xxx")
    run_id: str = Field(description="Run ID this artifact belongs to")
    node_id: str = Field(description="Workflow node that produced this artifact")
    name: str = Field(description="File-like artifact name, e.g. specification.json")
    artifact_type: ArtifactType = Field(default=ArtifactType.GENERIC)
    size_bytes: int = Field(default=0)
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class Artifact(ArtifactMetadata):
    content: Any = Field(description="Artifact content (JSON object, string, or markdown)")
