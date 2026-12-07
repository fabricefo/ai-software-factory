"""Model Context Protocol (MCP) Pydantic schemas for AI Software Factory."""

from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class MCPServerTransport(str, Enum):
    STDIO = "stdio"
    SSE = "sse"
    HTTP = "http"


class MCPServerStatus(str, Enum):
    DISCONNECTED = "disconnected"
    CONNECTING = "connecting"
    CONNECTED = "connected"
    ERROR = "error"


class MCPServerConfig(BaseModel):
    id: str = Field(..., description="Unique server identifier (e.g. filesystem, github, time)")
    name: str = Field(..., description="Human-readable server name")
    description: Optional[str] = Field(default="", description="Description of capabilities provided")
    transport: MCPServerTransport = Field(default=MCPServerTransport.STDIO, description="Transport type")
    
    # Stdio parameters
    command: Optional[str] = Field(default=None, description="Command executable (e.g. npx, uvx, python)")
    args: List[str] = Field(default_factory=list, description="Arguments for the executable")
    env: Dict[str, str] = Field(default_factory=dict, description="Environment variables for the subprocess")
    
    # SSE / HTTP parameters
    url: Optional[str] = Field(default=None, description="Remote server URL for SSE/HTTP transport")
    headers: Dict[str, str] = Field(default_factory=dict, description="Custom HTTP headers")
    
    # Connection controls
    timeout: int = Field(default=60, description="Per-tool-call timeout in seconds")
    connect_timeout: int = Field(default=30, description="Initial connection timeout in seconds")
    enabled: bool = Field(default=True, description="Whether this server is active")


class MCPToolDefinition(BaseModel):
    name: str = Field(..., description="Qualified tool name (e.g. mcp_filesystem_read_file)")
    original_name: str = Field(..., description="Raw name on the MCP server (e.g. read_file)")
    server_id: str = Field(..., description="ID of the providing MCP server")
    description: str = Field(default="", description="Tool documentation for LLM tool selection")
    input_schema: Dict[str, Any] = Field(default_factory=dict, description="JSON Schema for input parameters")


class MCPServerInfo(BaseModel):
    config: MCPServerConfig
    status: MCPServerStatus = Field(default=MCPServerStatus.DISCONNECTED)
    error_message: Optional[str] = Field(default=None)
    discovered_tools: List[MCPToolDefinition] = Field(default_factory=list)


class MCPToolCallRequest(BaseModel):
    server_id: Optional[str] = Field(default=None, description="Server ID (if known, or deduced from tool_name)")
    tool_name: str = Field(..., description="Tool name (qualified mcp_{server}_{tool} or original)")
    arguments: Dict[str, Any] = Field(default_factory=dict, description="Arguments dictionary matching input_schema")


class MCPToolCallResult(BaseModel):
    tool_name: str
    server_id: str
    success: bool
    result: Any = Field(default=None, description="Result payload if successful")
    error: Optional[str] = Field(default=None, description="Error message if failed")
    duration_ms: Optional[float] = Field(default=None, description="Execution duration in milliseconds")
