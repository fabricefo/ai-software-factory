"""Unit tests for LangGraph dynamic workflow compiler and state transitions."""

import pytest
from app.schemas.workflow import WorkflowDefinition, NodeDefinition, EdgeDefinition
from app.schemas.agent import AgentDefinition, LLMConfig
from app.schemas.common import NodeType, LLMProvider, Position
from app.registries.agent_registry import AgentRegistry
from app.registries.skill_registry import SkillRegistry
from app.engine.executor import NodeExecutor
from app.engine.compiler import WorkflowCompiler


@pytest.mark.asyncio
async def test_workflow_compilation_and_execution(tmp_path):
    skills_dir = tmp_path / "skills"
    agents_dir = tmp_path / "agents"
    skills_dir.mkdir()
    agents_dir.mkdir()

    s_reg = SkillRegistry(storage_dir=skills_dir)
    a_reg = AgentRegistry(storage_dir=agents_dir)

    # Register an agent
    agent = AgentDefinition(
        id="dev-agent",
        name="Developer",
        role="Senior Developer",
        system_prompt="You code features.",
        llm_config=LLMConfig(provider=LLMProvider.OPENAI, model="gpt-4o-mini"),
    )
    a_reg.register_agent(agent)

    executor = NodeExecutor(agent_registry=a_reg, skill_registry=s_reg)
    compiler = WorkflowCompiler(executor=executor)

    # Build simple 3-node workflow: START -> Dev -> END
    wf = WorkflowDefinition(
        id="test-wf",
        name="Simple WF",
        description="Testing compilation",
        nodes=[
            NodeDefinition(id="start", name="Start", type=NodeType.START, position=Position(x=0, y=0)),
            NodeDefinition(id="dev_node", name="Dev Step", type=NodeType.AGENT, agent_id="dev-agent", position=Position(x=100, y=0)),
            NodeDefinition(id="end", name="End", type=NodeType.END, position=Position(x=200, y=0)),
        ],
        edges=[
            EdgeDefinition(id="e1", source="start", target="dev_node"),
            EdgeDefinition(id="e2", source="dev_node", target="end"),
        ]
    )

    compiled = compiler.compile(wf)
    assert compiled is not None

    # Execute graph with initial state
    config = {"configurable": {"thread_id": "test_thread_1"}}
    initial_state = {
        "run_id": "test_run_1",
        "workflow_id": wf.id,
        "variables": {"project": "factory"},
        "node_history": [],
        "logs": [],
        "tokens_consumed": 0,
    }

    final_state = await compiled.ainvoke(initial_state, config=config)
    assert "dev_node" in final_state["node_history"]
    assert final_state["code_changes"] is not None
    assert len(final_state["code_changes"]) > 0
    assert final_state["tokens_consumed"] > 0
