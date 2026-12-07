"""FastAPI router for Model Context Protocol (MCP) servers and tools."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query

from app.dependencies import get_mcp_manager
from app.engine.mcp.manager import MCPClientManager
from app.schemas.mcp import (
    MCPServerConfig,
    MCPServerInfo,
    MCPToolCallRequest,
    MCPToolCallResult,
    MCPToolDefinition,
)

router = APIRouter(prefix="/api/mcp", tags=["mcp"])


@router.get("/servers", response_model=List[MCPServerInfo])
def list_servers(
    manager: MCPClientManager = Depends(get_mcp_manager),
) -> List[MCPServerInfo]:
    """List all registered MCP servers and their statuses."""
    return manager.list_servers()


@router.post("/servers", response_model=MCPServerInfo)
def register_server(
    config: MCPServerConfig,
    manager: MCPClientManager = Depends(get_mcp_manager),
) -> MCPServerInfo:
    """Register or update an MCP server configuration."""
    return manager.register_server(config, persist=True)


@router.get("/servers/{server_id}", response_model=MCPServerInfo)
def get_server(
    server_id: str,
    manager: MCPClientManager = Depends(get_mcp_manager),
) -> MCPServerInfo:
    """Get details for a specific MCP server."""
    server = manager.get_server(server_id)
    if not server:
        raise HTTPException(status_code=404, detail=f"Server '{server_id}' not found")
    return server


@router.delete("/servers/{server_id}")
def delete_server(
    server_id: str,
    manager: MCPClientManager = Depends(get_mcp_manager),
) -> dict:
    """Unregister an MCP server."""
    success = manager.unregister_server(server_id)
    if not success:
        raise HTTPException(status_code=404, detail=f"Server '{server_id}' not found")
    return {"status": "deleted", "server_id": server_id}


@router.post("/servers/{server_id}/discover", response_model=List[MCPToolDefinition])
async def discover_server_tools(
    server_id: str,
    manager: MCPClientManager = Depends(get_mcp_manager),
) -> List[MCPToolDefinition]:
    """Connect to an MCP server and refresh its discovered tools."""
    server = manager.get_server(server_id)
    if not server:
        raise HTTPException(status_code=404, detail=f"Server '{server_id}' not found")

    try:
        tools = await manager.connect_and_discover(server_id)
        return tools
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Failed to discover tools: {e}")


@router.get("/tools", response_model=List[MCPToolDefinition])
def list_tools(
    server_id: Optional[str] = Query(default=None, description="Optional server ID filter"),
    manager: MCPClientManager = Depends(get_mcp_manager),
) -> List[MCPToolDefinition]:
    """List all discovered MCP tools across servers."""
    return manager.list_tools(server_id=server_id)


@router.post("/tools/call", response_model=MCPToolCallResult)
async def call_tool(
    req: MCPToolCallRequest,
    manager: MCPClientManager = Depends(get_mcp_manager),
) -> MCPToolCallResult:
    """Execute an MCP tool call."""
    result = await manager.execute_tool(
        tool_name=req.tool_name,
        arguments=req.arguments,
        server_id=req.server_id,
    )
    if not result.success:
        # Return 200 with result.success=False for client inspection, or 400 if bad request
        return result
    return result
