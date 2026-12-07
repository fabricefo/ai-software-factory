"""Structured output schemas for software factory agent deliverables."""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class UserStoryItem(BaseModel):
    id: str = Field(description="Unique story identifier, e.g., US-001")
    title: str = Field(description="User story title")
    acceptance_criteria: List[str] = Field(default_factory=list, description="Verifiable acceptance criteria")
    priority: str = Field(default="P1", description="Priority level (P0, P1, P2)")


class SpecificationOutput(BaseModel):
    title: str = Field(description="Feature specification title")
    summary: str = Field(description="High-level description of functional goals")
    user_stories: List[UserStoryItem] = Field(default_factory=list)
    non_functional_requirements: List[str] = Field(default_factory=list)
    status: str = Field(default="ready_for_architecture")


class ArchitectureOutput(BaseModel):
    architecture_pattern: str = Field(description="Key pattern, e.g., Hexagonal, Clean, Event-Driven")
    adrs: List[str] = Field(default_factory=list, description="Architecture Decision Records")
    data_model: List[str] = Field(default_factory=list, description="Entity and schema definitions")
    interfaces: List[str] = Field(default_factory=list, description="API endpoints or service contracts")
    security_considerations: List[str] = Field(default_factory=list)
    status: str = Field(default="approved_by_architecture")


class WorkPackageTask(BaseModel):
    task_id: str = Field(description="Task identifier, e.g., T-001")
    name: str = Field(description="Concise task title")
    description: Optional[str] = None
    target_files: List[str] = Field(default_factory=list)
    dependencies: List[str] = Field(default_factory=list)


class TechPlanOutput(BaseModel):
    work_packages: List[WorkPackageTask] = Field(default_factory=list)
    estimated_effort: str = Field(default="1-2 days")
    risk_assessment: List[str] = Field(default_factory=list)
    status: str = Field(default="ready_for_development")


class CodeReviewOutput(BaseModel):
    decision: str = Field(description="'approved' or 'changes_requested'")
    score: int = Field(default=8, ge=0, le=10, description="Quality score from 0 to 10")
    positives: List[str] = Field(default_factory=list)
    actionable_feedback: List[str] = Field(default_factory=list)
    security_flag: bool = Field(default=False)


class QAReportOutput(BaseModel):
    status: str = Field(description="'passed' or 'failed'")
    tests_executed: int = Field(default=0)
    passed_count: int = Field(default=0)
    failed_count: int = Field(default=0)
    coverage_percentage: float = Field(default=90.0)
    defects_found: List[str] = Field(default_factory=list)


class TDDCodeDeliveryOutput(BaseModel):
    feature_name: str = Field(description="Name of the feature being implemented")
    test_framework: str = Field(default="pytest", description="Test framework used (pytest, vitest, etc.)")
    test_file_path: str = Field(description="Relative path of the new test file")
    test_code: str = Field(description="Full runnable test code covering acceptance criteria")
    source_patches: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="List of targeted patch operations (file_path, action, old_string, new_string, content)"
    )
    explanation: str = Field(default="", description="Technical rationale and architecture decisions")
    status: str = Field(default="implemented_with_tests")


class GenericAgentOutput(BaseModel):
    deliverable_type: str = Field(default="generic")
    data: Dict[str, Any] = Field(default_factory=dict)
    summary: str = Field(default="")
    status: str = Field(default="completed")
