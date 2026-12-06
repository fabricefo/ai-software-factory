"""Workflow, Node, and Edge schemas compatible with React Flow / LangGraph."""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from app.schemas.common import NodeType, Position


class NodeConfigOverrides(BaseModel):
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None
    timeout_seconds: Optional[int] = None
    custom_prompt_suffix: Optional[str] = None


class NodeDefinition(BaseModel):
    id: str = Field(..., description="Unique node ID in graph")
    type: NodeType = Field(default=NodeType.AGENT, description="Node execution type")
    name: str = Field(..., description="Human-friendly label for node")
    description: Optional[str] = Field(default="", description="Optional description/intent of this step")
    position: Position = Field(default_factory=Position)
    
    # Node - Agent linkage
    agent_id: Optional[str] = Field(default=None, description="Bound agent ID if type is Agent")
    extra_skills: List[str] = Field(default_factory=list, description="Additional skills specific to this node")
    config_overrides: NodeConfigOverrides = Field(default_factory=NodeConfigOverrides)
    
    # Specific node configuration
    condition_expression: Optional[str] = Field(default=None, description="Boolean python/js expression if type is Condition")
    human_approval_message: Optional[str] = Field(default=None, description="Message displayed to operator if Human Approval")
    timeout_seconds: Optional[int] = Field(default=None)
    
    # Custom input/output mappings
    input_mapping: Dict[str, str] = Field(default_factory=dict, description="State keys to map into node inputs")
    output_mapping: Dict[str, str] = Field(default_factory=dict, description="Node outputs to map back into state")


class EdgeDefinition(BaseModel):
    id: str = Field(..., description="Unique edge identifier")
    source: str = Field(..., description="Source node ID")
    target: str = Field(..., description="Target node ID")
    condition: Optional[str] = Field(default=None, description="Condition expression for conditional edges")
    label: Optional[str] = Field(default=None, description="Visual label on graph edge")
    is_default: bool = Field(default=False, description="Default edge when conditional branches are not met")


class WorkflowDefinition(BaseModel):
    id: str = Field(..., description="Unique workflow identifier")
    name: str = Field(..., description="Workflow title")
    description: Optional[str] = Field(default="", description="Detailed purpose of the workflow")
    version: str = Field(default="1.0.0", description="Semver version")
    variables: Dict[str, Any] = Field(default_factory=dict, description="Default global workflow variables")
    nodes: List[NodeDefinition] = Field(default_factory=list, description="List of graph nodes")
    edges: List[EdgeDefinition] = Field(default_factory=list, description="List of graph edges")
