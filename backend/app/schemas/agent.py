"""Agent schema definition decoupled from workflow nodes."""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from app.schemas.common import LLMProvider


class LLMConfig(BaseModel):
    provider: LLMProvider = Field(default=LLMProvider.OPENAI, description="LLM provider name")
    model: str = Field(default="gpt-4o", description="Target model identifier")
    temperature: float = Field(default=0.2, ge=0.0, le=2.0, description="Sampling temperature")
    max_tokens: int = Field(default=4096, description="Max generation tokens")
    api_base_url: Optional[str] = Field(default=None, description="Custom base URL for Ollama / vLLM / compatible APIs")


class RetryPolicy(BaseModel):
    max_retries: int = Field(default=3, ge=0, le=10, description="Max auto retries on node failure")
    backoff_factor: float = Field(default=1.5, ge=1.0, description="Exponential backoff multiplier")


class AgentDefinition(BaseModel):
    id: str = Field(..., description="Unique agent identifier (e.g. agent_developer)")
    name: str = Field(..., description="Display name (e.g. Software Developer)")
    role: str = Field(..., description="SDLC Role (e.g. Developer, QA, Architect)")
    description: str = Field(default="", description="High-level description of agent's mission")
    version: str = Field(default="1.0.0", description="Semver version")
    llm_config: LLMConfig = Field(default_factory=LLMConfig)
    system_prompt: str = Field(..., description="Base system instructions defining personality and role")
    skills: List[str] = Field(default_factory=list, description="IDs of pre-assigned skills")
    tools: List[str] = Field(default_factory=list, description="Allowed tool identifiers")
    mcp_servers: List[str] = Field(default_factory=list, description="MCP server identifiers")
    input_schema: Dict[str, Any] = Field(default_factory=dict, description="JSON Schema for required inputs")
    output_schema: Dict[str, Any] = Field(default_factory=dict, description="JSON Schema for structured outputs")
    retry_policy: RetryPolicy = Field(default_factory=RetryPolicy)
    timeout_seconds: int = Field(default=600, ge=1, description="Timeout limit per invocation")
    token_budget: int = Field(default=100000, description="Maximum token consumption per execution run")
