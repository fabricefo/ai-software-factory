"""LangGraph Shared State definition for Agentic Software Factory Studio."""

from typing import Any, Dict, List, Optional
from typing_extensions import TypedDict


class FactoryGraphState(TypedDict, total=False):
    """Global state shared across all nodes in the LangGraph execution."""
    run_id: str
    workflow_id: str
    iteration: int
    variables: Dict[str, Any]
    
    # SDLC Deliverables produced by nodes
    specification: Dict[str, Any]       # PO / BA
    architecture_design: Dict[str, Any] # Architect
    tech_plan: Dict[str, Any]           # Tech Lead
    code_changes: List[Dict[str, Any]]  # Developer
    code_review: Dict[str, Any]         # Code Reviewer
    qa_report: Dict[str, Any]           # QA Engineer
    security_report: Dict[str, Any]     # Security Engineer
    deployment_plan: Dict[str, Any]     # DevOps / SRE
    
    # Quality Gates & Feedback
    review_status: str   # 'approved', 'rejected', 'pending'
    qa_status: str       # 'passed', 'failed', 'pending'
    security_status: str # 'passed', 'failed', 'pending'
    feedback_notes: List[str]
    retry_count: int
    max_retries: int
    
    # Human-in-the-Loop Interrupts
    waiting_for_human: bool
    human_approval_node: Optional[str]
    human_decision: Optional[str] # 'approved', 'rejected'
    human_feedback: Optional[str]
    
    # Telemetry and Execution Context
    current_node: str
    node_history: List[str]
    logs: List[str]
    tokens_consumed: int
    last_error: Optional[str]
