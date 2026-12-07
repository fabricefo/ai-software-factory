"""Execution runtime, state, and event telemetry schemas."""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from app.schemas.common import NodeExecutionStatus, RunStatus
from app.schemas.workflow import WorkflowDefinition


class Artifact(BaseModel):
    id: str = Field(..., description="Unique artifact ID")
    name: str = Field(..., description="Artifact filename or label")
    type: str = Field(..., description="MIME or semantic type (spec, code, test_report, etc.)")
    content: Optional[str] = Field(default=None, description="Inline text content")
    path: Optional[str] = Field(default=None, description="File path if saved on filesystem")
    produced_by_node: str = Field(..., description="Node ID that produced this artifact")
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class NodeExecutionRecord(BaseModel):
    node_id: str
    status: NodeExecutionStatus = NodeExecutionStatus.PENDING
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    inputs: Dict[str, Any] = Field(default_factory=dict)
    outputs: Dict[str, Any] = Field(default_factory=dict)
    error_message: Optional[str] = None
    retry_count: int = 0
    tokens_used: int = 0
    duration_seconds: float = 0.0


class RunMetrics(BaseModel):
    total_tokens: int = 0
    estimated_cost_usd: float = 0.0
    duration_seconds: float = 0.0
    loop_count: int = 0


class HumanApprovalRequest(BaseModel):
    node_id: str
    prompt_message: str
    context: Dict[str, Any] = Field(default_factory=dict)
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class RunState(BaseModel):
    run_id: str
    workflow_id: str
    workflow_snapshot: WorkflowDefinition
    status: RunStatus = RunStatus.PENDING
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    
    current_node_id: Optional[str] = None
    state_data: Dict[str, Any] = Field(default_factory=dict)
    node_records: Dict[str, NodeExecutionRecord] = Field(default_factory=dict)
    artifacts: List[Artifact] = Field(default_factory=list)
    pending_approval: Optional[HumanApprovalRequest] = None
    metrics: RunMetrics = Field(default_factory=RunMetrics)
    error: Optional[str] = None
    forked_from_run_id: Optional[str] = None
    forked_from_checkpoint_id: Optional[str] = None


class RunEvent(BaseModel):
    event_type: str = Field(..., description="run_status | node_start | node_log | node_token | node_finish | approval_required")
    run_id: str
    node_id: Optional[str] = None
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    data: Dict[str, Any] = Field(default_factory=dict)


class CheckpointSnapshot(BaseModel):
    checkpoint_id: str
    checkpoint_ns: str = ""
    thread_id: str
    parent_checkpoint_id: Optional[str] = None
    next_nodes: List[str] = Field(default_factory=list)
    timestamp: Optional[str] = None
    step: Optional[int] = None
    source: Optional[str] = None
    values: Dict[str, Any] = Field(default_factory=dict)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ForkRunRequest(BaseModel):
    override_inputs: Optional[Dict[str, Any]] = None


class ReplayRunRequest(BaseModel):
    override_inputs: Optional[Dict[str, Any]] = None

