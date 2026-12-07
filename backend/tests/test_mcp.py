"""Tests for Model Context Protocol (MCP) client manager, tools discovery, and execution."""

import sys
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

from app.engine.mcp.manager import MCPClientManager
from app.engine.prompt_composer import PromptComposer
from app.main import app
from app.registries.skill_registry import SkillRegistry
from app.schemas.agent import AgentDefinition
from app.schemas.mcp import (
    MCPServerConfig,
    MCPServerStatus,
    MCPServerTransport,
    MCPToolDefinition,
)


@pytest.fixture
def temp_mcp_config(tmp_path: Path) -> Path:
    config_file = tmp_path / "mcp_servers.json"
    return config_file


@pytest.fixture
def mcp_manager(temp_mcp_config: Path) -> MCPClientManager:
    manager = MCPClientManager(config_file=temp_mcp_config)
    # Register the built-in SDLC tools server using python executable
    cfg = MCPServerConfig(
        id="sdlc-test",
        name="SDLC Test Server",
        description="Local SDLC utilities for test",
        transport=MCPServerTransport.STDIO,
        command=sys.executable,
        args=["-m", "app.engine.mcp.sdlc_server"],
        env={"PYTHONPATH": "."},
        timeout=10,
        connect_timeout=10,
        enabled=True,
    )
    manager.register_server(cfg)
    return manager


@pytest.mark.asyncio
async def test_mcp_server_registration_and_persistence(temp_mcp_config: Path):
    manager = MCPClientManager(config_file=temp_mcp_config)
    cfg = MCPServerConfig(
        id="demo-srv",
        name="Demo",
        transport=MCPServerTransport.STDIO,
        command="python3",
    )
    info = manager.register_server(cfg)
    assert info.config.id == "demo-srv"
    assert len(manager.list_servers()) == 1

    # Reload from disk
    new_manager = MCPClientManager(config_file=temp_mcp_config)
    assert len(new_manager.list_servers()) == 1
    loaded = new_manager.get_server("demo-srv")
    assert loaded is not None
    assert loaded.config.name == "Demo"

    # Unregister
    assert new_manager.unregister_server("demo-srv") is True
    assert len(new_manager.list_servers()) == 0


@pytest.mark.asyncio
async def test_mcp_tool_discovery_and_call(mcp_manager: MCPClientManager):
    # 1. Discover tools
    tools = await mcp_manager.connect_and_discover("sdlc-test")
    assert len(tools) >= 3
    tool_names = [t.original_name for t in tools]
    assert "validate_deliverable_structure" in tool_names
    assert "analyze_code_structure" in tool_names
    assert "lint_json" in tool_names

    server = mcp_manager.get_server("sdlc-test")
    assert server is not None
    assert server.status == MCPServerStatus.CONNECTED

    # 2. Call tool: analyze_code_structure
    code_sample = """
import os
import sys

class OrderProcessor:
    def process_order(self, order_id):
        pass

def calculate_total(price, qty):
    return price * qty
"""
    result = await mcp_manager.execute_tool(
        tool_name="analyze_code_structure",
        arguments={"code": code_sample, "language": "python"},
        server_id="sdlc-test",
    )
    assert result.success is True
    assert result.result["language"] == "python"
    assert result.result["loc"] > 5
    assert "calculate_total" in result.result["functions"]
    assert "OrderProcessor" in result.result["classes"]

    # 3. Call tool via qualified name (mcp_sdlc-test_lint_json)
    qualified_name = "mcp_sdlc-test_lint_json"
    result_lint = await mcp_manager.execute_tool(
        tool_name=qualified_name,
        arguments={"payload": '{"key": "value", "count": 42}'},
    )
    assert result_lint.success is True
    assert result_lint.result["valid"] is True
    assert result_lint.result["keys_count"] == 2


@pytest.mark.asyncio
async def test_mcp_error_handling(mcp_manager: MCPClientManager):
    # Call non-existent tool
    res = await mcp_manager.execute_tool(
        tool_name="non_existent_tool",
        arguments={},
    )
    assert res.success is False
    assert res.error is not None
    assert "Cannot resolve MCP server" in res.error

    # Call on disabled server
    srv = mcp_manager.get_server("sdlc-test")
    assert srv is not None
    srv.config.enabled = False
    res2 = await mcp_manager.execute_tool(
        tool_name="analyze_code_structure",
        arguments={"code": "print(1)"},
        server_id="sdlc-test",
    )
    assert res2.success is False
    assert res2.error is not None
    assert "disabled" in res2.error


def test_mcp_tools_in_prompt_composer(tmp_path: Path):
    skill_reg = SkillRegistry(storage_dir=tmp_path)
    composer = PromptComposer(skill_reg)
    agent = AgentDefinition(
        id="dev",
        name="Developer",
        role="Senior Developer",
        system_prompt="You write high quality code.",
        mcp_servers=["sdlc-tools"],
    )
    tools = [
        MCPToolDefinition(
            name="mcp_sdlc_analyze_code_structure",
            original_name="analyze_code_structure",
            server_id="sdlc-tools",
            description="Extract functions and classes",
            input_schema={"type": "object", "properties": {"code": {"type": "string"}}},
        )
    ]
    prompt = composer.compose_system_prompt(agent, skills=[], tools=tools)
    assert "Available External Tools (Model Context Protocol)" in prompt
    assert "mcp_sdlc_analyze_code_structure" in prompt
    assert "Extract functions and classes" in prompt


def test_mcp_api_endpoints():
    client = TestClient(app)

    # 1. List servers
    resp = client.get("/api/mcp/servers")
    assert resp.status_code == 200
    servers = resp.json()
    assert isinstance(servers, list)

    # 2. Register temporary test server via API
    test_srv = {
        "id": "api-test-srv",
        "name": "API Test Server",
        "description": "Created via API test",
        "transport": "stdio",
        "command": sys.executable,
        "args": ["-m", "app.engine.mcp.sdlc_server"],
        "env": {"PYTHONPATH": "."},
        "enabled": True,
    }
    create_resp = client.post("/api/mcp/servers", json=test_srv)
    assert create_resp.status_code == 200
    assert create_resp.json()["config"]["id"] == "api-test-srv"

    # 3. Discover tools via API
    disc_resp = client.post("/api/mcp/servers/api-test-srv/discover")
    assert disc_resp.status_code == 200
    tools = disc_resp.json()
    assert len(tools) >= 3

    # 4. List tools via API
    tools_resp = client.get("/api/mcp/tools")
    assert tools_resp.status_code == 200
    all_tools = tools_resp.json()
    assert any(t["server_id"] == "api-test-srv" for t in all_tools)

    # 5. Call tool via API
    call_payload = {
        "server_id": "api-test-srv",
        "tool_name": "lint_json",
        "arguments": {"payload": '{"test": 123}'},
    }
    call_resp = client.post("/api/mcp/tools/call", json=call_payload)
    assert call_resp.status_code == 200
    call_json = call_resp.json()
    assert call_json["success"] is True
    assert call_json["result"]["valid"] is True

    # 6. Delete server via API
    del_resp = client.delete("/api/mcp/servers/api-test-srv")
    assert del_resp.status_code == 200
    assert del_resp.json()["status"] == "deleted"
