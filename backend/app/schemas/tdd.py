"""Schemas for TDD code generation, targeted patches, AST verification, and rollback."""

from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class PatchAction(str, Enum):
    CREATE = "create"
    PATCH = "patch"
    DELETE = "delete"


class CodePatchOperation(BaseModel):
    file_path: str = Field(description="Relative path of the target file, e.g. 'src/services/auth.py'")
    action: PatchAction = Field(default=PatchAction.PATCH, description="Action: create, patch, or delete")
    old_string: Optional[str] = Field(
        default=None,
        description="Exact or fuzzy text to locate and replace (required for action='patch')"
    )
    new_string: Optional[str] = Field(
        default=None,
        description="New replacement text (for patch or content)"
    )
    content: Optional[str] = Field(
        default=None,
        description="Full file content when action='create'"
    )


class CodePatchPlan(BaseModel):
    title: str = Field(default="TDD Implementation Patch", description="Summary title of the patch plan")
    description: Optional[str] = Field(default=None, description="Detailed motivation and context of the changes")
    base_dir: Optional[str] = Field(default=".", description="Base directory to resolve relative paths")
    operations: List[CodePatchOperation] = Field(default_factory=list, description="Ordered list of patch operations")
    dry_run: bool = Field(default=False, description="If True, only simulate and validate without disk writes")
    validate_syntax: bool = Field(default=True, description="Verify language syntax (AST) before applying")


class OperationResult(BaseModel):
    file_path: str
    action: PatchAction
    success: bool
    diff: Optional[str] = None
    original_backup: Optional[str] = None
    error: Optional[str] = None


class PatchExecutionResult(BaseModel):
    plan_title: str
    success: bool
    dry_run: bool
    applied_count: int = 0
    total_count: int = 0
    operations: List[OperationResult] = Field(default_factory=list)
    syntax_valid: bool = True
    syntax_errors: List[str] = Field(default_factory=list)
    message: str = ""


class RollbackRequest(BaseModel):
    base_dir: Optional[str] = Field(default=".", description="Base directory of the repository")
    backups: Dict[str, Optional[str]] = Field(
        description="Dictionary mapping file_path to original_content (or None if file was newly created)"
    )


class RollbackResult(BaseModel):
    success: bool
    restored_files: List[str] = Field(default_factory=list)
    deleted_files: List[str] = Field(default_factory=list)
    errors: List[str] = Field(default_factory=list)


class TDDGenerationRequest(BaseModel):
    feature_name: str
    specification: str
    acceptance_criteria: List[str] = Field(default_factory=list)
    target_framework: str = Field(default="pytest", description="pytest, jest, vitest, unittest")
    existing_files: Dict[str, str] = Field(default_factory=dict, description="Context files {path: content}")


class TDDDeliverable(BaseModel):
    feature_name: str
    test_framework: str
    test_file_path: str
    test_code: str
    implementation_patches: List[CodePatchOperation] = Field(default_factory=list)
    explanation: str
    estimated_coverage: str = "100%"
