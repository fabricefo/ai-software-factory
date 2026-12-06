"""Common enums and shared schemas for Agentic Software Factory Studio."""

from enum import Enum
from pydantic import BaseModel, Field


class LLMProvider(str, Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    MISTRAL = "mistral"
    OLLAMA = "ollama"
    MOCK = "mock"


class NodeType(str, Enum):
    START = "Start"
    END = "End"
    AGENT = "Agent"
    HUMAN_APPROVAL = "Human Approval"
    CONDITION = "Condition"
    TOOL = "Tool"
    SUBGRAPH = "Subgraph"
    PARALLEL = "Parallel"
    JOIN = "Join"


class RunStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    WAITING_APPROVAL = "waiting_approval"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class NodeExecutionStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"
    WAITING_APPROVAL = "waiting_approval"


class Position(BaseModel):
    x: float = Field(default=0.0, description="X coordinate on canvas")
    y: float = Field(default=0.0, description="Y coordinate on canvas")
