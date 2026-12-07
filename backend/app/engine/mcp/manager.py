"""MCP Client Manager for AI Software Factory.

Discovers tools from local (stdio) and remote (sse/http) MCP servers,
manages server status, and executes tool calls asynchronously.
"""

import asyncio
import json
import logging
import os
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.schemas.mcp import (
    MCPServerConfig,
    MCPServerInfo,
    MCPServerStatus,
    MCPServerTransport,
    MCPToolCallResult,
    MCPToolDefinition,
)

logger = logging.getLogger(__name__)


class MCPClientManager:
    """Manages MCP server registrations, tool discovery, and tool executions."""

    def __init__(self, config_file: Optional[Path] = None):
        self.config_file = config_file
        self.servers: Dict[str, MCPServerInfo] = {}
        # Map of tool_name (both qualified and raw) to MCPToolDefinition
        self.tools: Dict[str, MCPToolDefinition] = {}
        self._load_from_disk()

    def _load_from_disk(self) -> None:
        """Load server configs from disk if file exists."""
        if not self.config_file or not self.config_file.exists():
            return

        try:
            with open(self.config_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            servers_list = data if isinstance(data, list) else data.get("servers", [])
            for item in servers_list:
                try:
                    cfg = MCPServerConfig(**item)
                    self.register_server(cfg, persist=False)
                except Exception as e:
                    logger.warning("Failed to parse MCP server config item: %s (%s)", item, e)
        except Exception as e:
            logger.error("Failed to read MCP config file %s: %s", self.config_file, e)

    def _save_to_disk(self) -> None:
        """Persist current server configurations to disk."""
        if not self.config_file:
            return

        try:
            self.config_file.parent.mkdir(parents=True, exist_ok=True)
            data = [
                s.config.model_dump(mode="json")
                for s in self.servers.values()
            ]
            with open(self.config_file, "w", encoding="utf-8") as f:
                json.dump({"servers": data}, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error("Failed to save MCP config file %s: %s", self.config_file, e)

    def register_server(self, config: MCPServerConfig, persist: bool = True) -> MCPServerInfo:
        """Register or update an MCP server configuration."""
        existing = self.servers.get(config.id)
        tools = existing.discovered_tools if existing else []
        info = MCPServerInfo(
            config=config,
            status=MCPServerStatus.DISCONNECTED,
            discovered_tools=tools,
        )
        self.servers[config.id] = info
        if persist:
            self._save_to_disk()
        return info

    def unregister_server(self, server_id: str) -> bool:
        """Unregister an MCP server and remove its associated tools."""
        if server_id not in self.servers:
            return False

        del self.servers[server_id]
        # Clean up tool index
        keys_to_remove = [k for k, v in self.tools.items() if v.server_id == server_id]
        for k in keys_to_remove:
            del self.tools[k]

        self._save_to_disk()
        return True

    def get_server(self, server_id: str) -> Optional[MCPServerInfo]:
        """Get server info by ID."""
        return self.servers.get(server_id)

    def list_servers(self) -> List[MCPServerInfo]:
        """List all registered MCP servers."""
        return list(self.servers.values())

    def list_tools(self, server_id: Optional[str] = None) -> List[MCPToolDefinition]:
        """List discovered tools, optionally filtered by server_id."""
        seen = set()
        result: List[MCPToolDefinition] = []
        for tool in self.tools.values():
            if server_id and tool.server_id != server_id:
                continue
            if tool.name not in seen:
                seen.add(tool.name)
                result.append(tool)
        return result

    def get_tools_for_agent(self, agent_mcp_servers: List[str], agent_tools: List[str]) -> List[MCPToolDefinition]:
        """Get all tools available to an agent based on its assigned servers and tool names."""
        selected: Dict[str, MCPToolDefinition] = {}

        # 1. Include all tools from agent's assigned MCP servers
        for server_id in agent_mcp_servers:
            server = self.servers.get(server_id)
            if server and server.config.enabled:
                for tool in server.discovered_tools:
                    selected[tool.name] = tool

        # 2. Include specifically listed tools
        for tool_name in agent_tools:
            if tool_name in self.tools:
                t = self.tools[tool_name]
                selected[t.name] = t
            else:
                # Check for match on original_name
                for t in self.tools.values():
                    if t.original_name == tool_name:
                        selected[t.name] = t
                        break

        return list(selected.values())

    async def connect_and_discover(self, server_id: str) -> List[MCPToolDefinition]:
        """Connect to an MCP server, list available tools, and update registry."""
        server = self.servers.get(server_id)
        if not server:
            raise ValueError(f"MCP server '{server_id}' not found")

        config = server.config
        if not config.enabled:
            server.status = MCPServerStatus.DISCONNECTED
            server.error_message = "Server is disabled"
            return []

        server.status = MCPServerStatus.CONNECTING
        server.error_message = None

        try:
            discovered_tools: List[MCPToolDefinition] = []

            if config.transport == MCPServerTransport.STDIO:
                discovered_tools = await self._discover_stdio(config)
            elif config.transport in (MCPServerTransport.SSE, MCPServerTransport.HTTP):
                discovered_tools = await self._discover_sse(config)
            else:
                raise ValueError(f"Unsupported transport: {config.transport}")

            server.discovered_tools = discovered_tools
            server.status = MCPServerStatus.CONNECTED
            server.error_message = None

            # Index tools
            for tool in discovered_tools:
                self.tools[tool.name] = tool
                # Index by original name too if unique
                if tool.original_name not in self.tools:
                    self.tools[tool.original_name] = tool

            return discovered_tools

        except Exception as e:
            server.status = MCPServerStatus.ERROR
            server.error_message = str(e)
            logger.error("Failed to connect to MCP server %s: %s", server_id, e)
            raise

    async def _discover_stdio(self, config: MCPServerConfig) -> List[MCPToolDefinition]:
        """Discover tools via stdio client."""
        if not config.command:
            raise ValueError(f"Command executable required for stdio server '{config.id}'")

        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client

        env = os.environ.copy()
        if config.env:
            env.update(config.env)

        params = StdioServerParameters(
            command=config.command,
            args=config.args,
            env=env,
        )

        async with asyncio.timeout(config.connect_timeout):
            async with stdio_client(params) as (read_stream, write_stream):
                async with ClientSession(read_stream, write_stream) as session:
                    await session.initialize()
                    tools_result = await session.list_tools()
                    
                    return [
                        MCPToolDefinition(
                            name=f"mcp_{config.id}_{t.name}",
                            original_name=t.name,
                            server_id=config.id,
                            description=t.description or "",
                            input_schema=t.input_schema or {},
                        )
                        for t in tools_result.tools
                    ]

    async def _discover_sse(self, config: MCPServerConfig) -> List[MCPToolDefinition]:
        """Discover tools via SSE / HTTP client."""
        if not config.url:
            raise ValueError(f"URL required for SSE/HTTP server '{config.id}'")

        from mcp import ClientSession
        from mcp.client.sse import sse_client

        async with asyncio.timeout(config.connect_timeout):
            async with sse_client(
                url=config.url,
                headers=config.headers or None,
                timeout=float(config.connect_timeout),
            ) as (read_stream, write_stream):
                async with ClientSession(read_stream, write_stream) as session:
                    await session.initialize()
                    tools_result = await session.list_tools()

                    return [
                        MCPToolDefinition(
                            name=f"mcp_{config.id}_{t.name}",
                            original_name=t.name,
                            server_id=config.id,
                            description=t.description or "",
                            input_schema=t.input_schema or {},
                        )
                        for t in tools_result.tools
                    ]

    async def discover_all(self) -> Dict[str, List[MCPToolDefinition]]:
        """Attempt to discover tools from all enabled servers."""
        results: Dict[str, List[MCPToolDefinition]] = {}
        for server_id, server in self.servers.items():
            if not server.config.enabled:
                continue
            try:
                tools = await self.connect_and_discover(server_id)
                results[server_id] = tools
            except Exception as e:
                logger.warning("Could not auto-discover tools for %s: %s", server_id, e)
                results[server_id] = []
        return results

    async def execute_tool(
        self,
        tool_name: str,
        arguments: Dict[str, Any],
        server_id: Optional[str] = None,
    ) -> MCPToolCallResult:
        """Execute a tool call against the appropriate MCP server."""
        start_time = time.perf_counter()

        # 1. Resolve server and original tool name
        target_server_id = server_id
        original_tool_name = tool_name

        if tool_name in self.tools:
            target_tool = self.tools[tool_name]
            target_server_id = target_tool.server_id
            original_tool_name = target_tool.original_name
        elif not target_server_id:
            # Check if name is formatted as mcp_{server_id}_{tool_name}
            if tool_name.startswith("mcp_"):
                parts = tool_name[4:].split("_", 1)
                if len(parts) == 2 and parts[0] in self.servers:
                    target_server_id = parts[0]
                    original_tool_name = parts[1]

        if not target_server_id or target_server_id not in self.servers:
            return MCPToolCallResult(
                tool_name=tool_name,
                server_id=target_server_id or "unknown",
                success=False,
                error=f"Cannot resolve MCP server for tool '{tool_name}'",
                duration_ms=(time.perf_counter() - start_time) * 1000.0,
            )

        server = self.servers[target_server_id]
        config = server.config

        if not config.enabled:
            return MCPToolCallResult(
                tool_name=tool_name,
                server_id=target_server_id,
                success=False,
                error=f"MCP server '{target_server_id}' is disabled",
                duration_ms=(time.perf_counter() - start_time) * 1000.0,
            )

        try:
            if config.transport == MCPServerTransport.STDIO:
                result_payload = await self._execute_stdio(
                    config, original_tool_name, arguments
                )
            elif config.transport in (MCPServerTransport.SSE, MCPServerTransport.HTTP):
                result_payload = await self._execute_sse(
                    config, original_tool_name, arguments
                )
            else:
                raise ValueError(f"Unsupported transport: {config.transport}")

            duration = (time.perf_counter() - start_time) * 1000.0
            return MCPToolCallResult(
                tool_name=tool_name,
                server_id=target_server_id,
                success=True,
                result=result_payload,
                duration_ms=round(duration, 2),
            )

        except Exception as e:
            duration = (time.perf_counter() - start_time) * 1000.0
            logger.error("Execution failed for tool '%s' on '%s': %s", original_tool_name, target_server_id, e)
            return MCPToolCallResult(
                tool_name=tool_name,
                server_id=target_server_id,
                success=False,
                error=str(e),
                duration_ms=round(duration, 2),
            )

    async def _execute_stdio(
        self,
        config: MCPServerConfig,
        tool_name: str,
        arguments: Dict[str, Any],
    ) -> Any:
        """Execute tool call over stdio transport."""
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client

        env = os.environ.copy()
        if config.env:
            env.update(config.env)

        params = StdioServerParameters(
            command=config.command,
            args=config.args,
            env=env,
        )

        async with asyncio.timeout(config.timeout):
            async with stdio_client(params) as (read_stream, write_stream):
                async with ClientSession(read_stream, write_stream) as session:
                    await session.initialize()
                    call_result = await session.call_tool(tool_name, arguments)
                    return self._format_call_result(call_result)

    async def _execute_sse(
        self,
        config: MCPServerConfig,
        tool_name: str,
        arguments: Dict[str, Any],
    ) -> Any:
        """Execute tool call over SSE transport."""
        from mcp import ClientSession
        from mcp.client.sse import sse_client

        async with asyncio.timeout(config.timeout):
            async with sse_client(
                url=config.url,
                headers=config.headers or None,
                timeout=float(config.timeout),
            ) as (read_stream, write_stream):
                async with ClientSession(read_stream, write_stream) as session:
                    await session.initialize()
                    call_result = await session.call_tool(tool_name, arguments)
                    return self._format_call_result(call_result)

    def _format_call_result(self, call_result: Any) -> Any:
        """Extract and format payload from CallToolResult."""
        if hasattr(call_result, "is_error") and call_result.is_error:
            error_texts = [
                item.text if hasattr(item, "text") else str(item)
                for item in getattr(call_result, "content", [])
            ]
            raise RuntimeError(f"MCP Tool returned error: {'; '.join(error_texts)}")

        content = getattr(call_result, "content", [])
        if not content:
            return None

        formatted = []
        for item in content:
            if hasattr(item, "text"):
                try:
                    # Parse JSON if output is JSON formatted
                    formatted.append(json.loads(item.text))
                except Exception:
                    formatted.append(item.text)
            else:
                formatted.append(str(item))

        if len(formatted) == 1:
            return formatted[0]
        return formatted
