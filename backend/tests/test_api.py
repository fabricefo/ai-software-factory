import pytest
import asyncio
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.schemas.common import NodeType

@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c

@pytest.mark.asyncio
async def test_health_check(client: AsyncClient):
    res = await client.get("/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert data["service"] == "agentic-software-factory-studio"

@pytest.mark.asyncio
async def test_workflows_crud_and_export_import(client: AsyncClient):
    # List workflows
    res = await client.get("/api/workflows")
    assert res.status_code == 200
    workflows = res.json()
    assert len(workflows) >= 1
    ref_wf = next((w for w in workflows if w["id"] == "wf-sdlc-reference"), None)
    assert ref_wf is not None
    assert ref_wf["name"] == "SDLC Reference Workflow"

    # Get specific workflow
    res = await client.get("/api/workflows/wf-sdlc-reference")
    assert res.status_code == 200
    assert res.json()["id"] == "wf-sdlc-reference"

    # Get non-existent workflow
    res = await client.get("/api/workflows/non-existent-wf")
    assert res.status_code == 404

    # Create new workflow
    new_wf_data = {
        "id": "wf-custom-test",
        "name": "Custom Test Workflow",
        "description": "A workflow created during API tests",
        "nodes": [
            {
                "id": "start-1",
                "name": "Start Node",
                "type": NodeType.START.value,
                "position": {"x": 0, "y": 0},
            },
            {
                "id": "end-1",
                "name": "End Node",
                "type": NodeType.END.value,
                "position": {"x": 200, "y": 0},
            },
        ],
        "edges": [
            {"id": "e1", "source": "start-1", "target": "end-1"}
        ],
    }
    create_res = await client.post("/api/workflows", json=new_wf_data)
    assert create_res.status_code == 201
    created_wf = create_res.json()
    assert created_wf["id"] == "wf-custom-test"

    # Update workflow
    created_wf["name"] = "Updated Custom Test Workflow"
    update_res = await client.post("/api/workflows", json=created_wf)
    assert update_res.status_code == 201
    assert update_res.json()["name"] == "Updated Custom Test Workflow"

    # Export workflow
    export_res = await client.get("/api/workflows/wf-custom-test/export/json")
    assert export_res.status_code == 200
    exported_data = export_res.text

    # Delete workflow
    del_res = await client.delete("/api/workflows/wf-custom-test")
    assert del_res.status_code == 204

    # Import exported workflow back
    import_res = await client.post(
        "/api/workflows/import/json",
        content=exported_data,
        headers={"Content-Type": "text/plain"},
    )
    assert import_res.status_code == 200
    assert import_res.json()["id"] == "wf-custom-test"

    # Clean up
    await client.delete("/api/workflows/wf-custom-test")

@pytest.mark.asyncio
async def test_agents_crud(client: AsyncClient):
    # List agents
    res = await client.get("/api/agents")
    assert res.status_code == 200
    agents = res.json()
    assert len(agents) >= 8

    # Get specific agent
    res = await client.get("/api/agents/agent-architect")
    assert res.status_code == 200
    assert res.json()["role"] == "Software Architect"

    # 404 on missing
    res = await client.get("/api/agents/agent-non-existent")
    assert res.status_code == 404

    # Create new agent
    new_agent = {
        "id": "agent-test-specialist",
        "name": "Test Automation Specialist",
        "role": "QA Specialist",
        "description": "Specialized in API and regression testing",
        "system_prompt": "You are a testing expert.",
        "skills": ["skill-testing-qa"],
        "model": "gpt-4o",
    }
    create_res = await client.post("/api/agents", json=new_agent)
    assert create_res.status_code == 201
    assert create_res.json()["id"] == "agent-test-specialist"

    # Update agent
    new_agent["role"] = "Lead QA Specialist"
    new_agent["llm_config"] = {"model": "gpt-4o", "temperature": 0.4}
    update_res = await client.post("/api/agents", json=new_agent)
    assert update_res.status_code == 201
    assert update_res.json()["role"] == "Lead QA Specialist"
    assert update_res.json()["llm_config"]["temperature"] == 0.4

    # Delete agent
    del_res = await client.delete("/api/agents/agent-test-specialist")
    assert del_res.status_code == 204

    # Confirm deletion
    get_res = await client.get("/api/agents/agent-test-specialist")
    assert get_res.status_code == 404

@pytest.mark.asyncio
async def test_skills_crud(client: AsyncClient):
    # List skills
    res = await client.get("/api/skills")
    assert res.status_code == 200
    skills = res.json()
    assert len(skills) >= 8

    # Get specific skill
    spec_skill = next((s for s in skills if s["name"] == "Specification SDD"), None)
    assert spec_skill is not None
    res = await client.get("/api/skills/Specification SDD")
    assert res.status_code == 200
    assert res.json()["name"] == "Specification SDD"

    # 404 on missing
    res = await client.get("/api/skills/skill-non-existent")
    assert res.status_code == 404

    # Create new skill
    new_skill = {
        "name": "Custom Test Skill",
        "description": "A skill created for integration testing",
        "metadata": {
            "name": "Custom Test Skill",
            "description": "A skill created for integration testing",
            "category": "qa",
            "tags": ["testing", "api"],
        },
        "instructions": "# Custom Testing Skill\n\nFollow test procedures.",
    }
    create_res = await client.post("/api/skills", json=new_skill)
    assert create_res.status_code == 201
    assert create_res.json()["name"] == "Custom Test Skill"

    # Get raw skill md
    raw_res = await client.get("/api/skills/Custom Test Skill/raw")
    assert raw_res.status_code == 200
    assert "Custom Test Skill" in raw_res.text

    # Delete skill
    del_res = await client.delete("/api/skills/Custom Test Skill")
    assert del_res.status_code == 204

    # Confirm deletion
    get_res = await client.get("/api/skills/Custom Test Skill")
    assert get_res.status_code == 404

@pytest.mark.asyncio
async def test_run_lifecycle_and_human_in_the_loop(client: AsyncClient):
    # Create a new run from reference workflow
    create_res = await client.post(
        "/api/runs",
        json={
            "workflow_id": "wf-sdlc-reference",
            "initial_variables": {"task": "Implement OAuth2 Token Refresh"},
        },
    )
    assert create_res.status_code == 201
    run_info = create_res.json()
    run_id = run_info["run_id"]
    assert run_info["status"] == "pending"

    # List runs
    list_res = await client.get("/api/runs")
    assert list_res.status_code == 200
    assert any(r["run_id"] == run_id for r in list_res.json())

    # Start the run
    start_res = await client.post(f"/api/runs/{run_id}/start")
    assert start_res.status_code == 200

    # Poll until execution pauses at Human Approval node
    run_data = {}
    for _ in range(30):
        await asyncio.sleep(0.15)
        st_res = await client.get(f"/api/runs/{run_id}")
        assert st_res.status_code == 200
        run_data = st_res.json()
        if run_data.get("status") == "waiting_approval":
            break

    assert run_data.get("status") == "waiting_approval"
    assert run_data.get("pending_approval") is not None
    assert run_data["pending_approval"]["node_id"] == "node-approval"
    assert "specification" in run_data["pending_approval"]["context"]

    # Submit human approval to resume workflow
    approve_res = await client.post(
        f"/api/runs/{run_id}/approve",
        json={"decision": "approved", "feedback": "Architecture and QA validated."},
    )
    assert approve_res.status_code == 200

    # Poll until completed
    for _ in range(30):
        await asyncio.sleep(0.15)
        st_res = await client.get(f"/api/runs/{run_id}")
        run_data = st_res.json()
        if run_data.get("status") == "completed":
            break

    assert run_data.get("status") == "completed"
    assert run_data.get("completed_at") is not None
    assert "code_changes" in run_data.get("state_data", {})

@pytest.mark.asyncio
async def test_run_cancellation(client: AsyncClient):
    create_res = await client.post(
        "/api/runs",
        json={"workflow_id": "wf-sdlc-reference"},
    )
    assert create_res.status_code == 201
    run_id = create_res.json()["run_id"]

    # Cancel the run
    cancel_res = await client.post(f"/api/runs/{run_id}/cancel")
    assert cancel_res.status_code == 200
    assert cancel_res.json()["status"] == "cancelled"

@pytest.mark.asyncio
async def test_run_sse_stream(client: AsyncClient):
    # Test streaming events on a run
    create_res = await client.post(
        "/api/runs",
        json={"workflow_id": "wf-sdlc-reference"},
    )
    run_id = create_res.json()["run_id"]

    # Cancel run so it emits terminal event and closes cleanly
    await client.post(f"/api/runs/{run_id}/cancel")

    events = []
    async with client.stream("GET", f"/api/runs/{run_id}/stream") as response:
        assert response.status_code == 200
        async for line in response.aiter_lines():
            if line.startswith("data:"):
                events.append(line)

    assert len(events) >= 1


@pytest.mark.asyncio
async def test_run_artifacts_creation_and_retrieval(client: AsyncClient):
    """Test that deliverables produced during a run are automatically persisted as artifacts and retrievable via API."""
    import asyncio
    create_res = await client.post(
        "/api/runs",
        json={"workflow_id": "wf-sdlc-reference"},
    )
    assert create_res.status_code == 201
    run_id = create_res.json()["run_id"]

    # Start run
    start_res = await client.post(f"/api/runs/{run_id}/start")
    assert start_res.status_code == 200

    # Poll until nodes have executed and pause at approval gate
    for _ in range(30):
        await asyncio.sleep(0.1)
        st_res = await client.get(f"/api/runs/{run_id}")
        if st_res.json().get("status") in ("waiting_approval", "completed"):
            break

    # Check artifacts list
    art_res = await client.get(f"/api/runs/{run_id}/artifacts")
    assert art_res.status_code == 200
    artifacts = art_res.json()
    assert len(artifacts) >= 1

    # Verify first artifact details
    first_art = artifacts[0]
    assert "id" in first_art
    assert "artifact_type" in first_art
    assert first_art["run_id"] == run_id

    # Get artifact content
    art_detail_res = await client.get(f"/api/runs/{run_id}/artifacts/{first_art['id']}")
    assert art_detail_res.status_code == 200
    detail = art_detail_res.json()
    assert "content" in detail
    assert detail["id"] == first_art["id"]
