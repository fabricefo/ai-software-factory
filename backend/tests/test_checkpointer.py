import pytest
import asyncio
from pathlib import Path
from httpx import AsyncClient, ASGITransport

from app.main import app
from app.engine.checkpointer import CheckpointerProvider
from langgraph.checkpoint.memory import MemorySaver


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest.mark.asyncio
async def test_checkpointer_provider_memory_and_sqlite(tmp_path: Path):
    """Test CheckpointerProvider with memory and sqlite backends."""
    # Test Memory backend
    mem_provider = CheckpointerProvider(backend_type="memory")
    mem_saver = await mem_provider.get_saver()
    assert mem_saver is not None
    assert isinstance(mem_saver, MemorySaver)
    await mem_provider.close()

    # Test SQLite backend
    db_file = tmp_path / "test_checkpoints.sqlite"
    sqlite_provider = CheckpointerProvider(backend_type="sqlite", sqlite_path=str(db_file))
    sqlite_saver = await sqlite_provider.get_saver()
    assert sqlite_saver is not None
    assert type(sqlite_saver).__name__ == "AsyncSqliteSaver"
    assert db_file.exists()
    await sqlite_provider.close()


@pytest.mark.asyncio
async def test_run_checkpoints_retrieval(client: AsyncClient):
    """Test retrieving checkpoints recorded during a workflow run."""
    # Create and run workflow
    create_res = await client.post(
        "/api/runs",
        json={"workflow_id": "wf-sdlc-reference"},
    )
    assert create_res.status_code == 201
    run_id = create_res.json()["run_id"]

    start_res = await client.post(f"/api/runs/{run_id}/start")
    assert start_res.status_code == 200

    # Wait for execution to advance to human approval
    for _ in range(30):
        await asyncio.sleep(0.1)
        st_res = await client.get(f"/api/runs/{run_id}")
        if st_res.json().get("status") in ("waiting_approval", "completed"):
            break

    # Get checkpoints
    cp_res = await client.get(f"/api/runs/{run_id}/checkpoints")
    assert cp_res.status_code == 200
    checkpoints = cp_res.json()
    assert len(checkpoints) >= 1

    # Verify structure of first checkpoint
    first_cp = checkpoints[0]
    assert "checkpoint_id" in first_cp
    assert first_cp["thread_id"] == run_id
    assert "values" in first_cp

    # Get specific checkpoint by id
    single_res = await client.get(f"/api/runs/{run_id}/checkpoints/{first_cp['checkpoint_id']}")
    assert single_res.status_code == 200
    assert single_res.json()["checkpoint_id"] == first_cp["checkpoint_id"]


@pytest.mark.asyncio
async def test_time_travel_fork_run(client: AsyncClient):
    """Test branching/forking a new run from a historical checkpoint."""
    # 1. Create and start parent run
    create_res = await client.post(
        "/api/runs",
        json={"workflow_id": "wf-sdlc-reference"},
    )
    assert create_res.status_code == 201
    parent_run_id = create_res.json()["run_id"]

    start_res = await client.post(f"/api/runs/{parent_run_id}/start")
    assert start_res.status_code == 200

    for _ in range(30):
        await asyncio.sleep(0.1)
        st_res = await client.get(f"/api/runs/{parent_run_id}")
        if st_res.json().get("status") in ("waiting_approval", "completed"):
            break

    # 2. Get checkpoints
    cp_res = await client.get(f"/api/runs/{parent_run_id}/checkpoints")
    assert cp_res.status_code == 200
    checkpoints = cp_res.json()
    assert len(checkpoints) >= 1
    target_cp = checkpoints[-1]  # or any checkpoint

    # 3. Fork from checkpoint
    fork_res = await client.post(
        f"/api/runs/{parent_run_id}/checkpoints/{target_cp['checkpoint_id']}/fork",
        json={"override_inputs": {"custom_feature_flag": True}},
    )
    assert fork_res.status_code == 200
    forked_run = fork_res.json()

    assert forked_run["run_id"] != parent_run_id
    assert forked_run["forked_from_run_id"] == parent_run_id
    assert forked_run["forked_from_checkpoint_id"] == target_cp["checkpoint_id"]
    assert forked_run["state_data"].get("custom_feature_flag") is True


@pytest.mark.asyncio
async def test_time_travel_replay_run(client: AsyncClient):
    """Test replaying execution from a historical checkpoint with state override."""
    # 1. Create and start run
    create_res = await client.post(
        "/api/runs",
        json={"workflow_id": "wf-sdlc-reference"},
    )
    assert create_res.status_code == 201
    run_id = create_res.json()["run_id"]

    start_res = await client.post(f"/api/runs/{run_id}/start")
    assert start_res.status_code == 200

    for _ in range(30):
        await asyncio.sleep(0.1)
        st_res = await client.get(f"/api/runs/{run_id}")
        if st_res.json().get("status") in ("waiting_approval", "completed"):
            break

    # 2. Get checkpoints
    cp_res = await client.get(f"/api/runs/{run_id}/checkpoints")
    assert cp_res.status_code == 200
    checkpoints = cp_res.json()
    assert len(checkpoints) >= 1
    # Pick a checkpoint that has a parent or step
    target_cp = checkpoints[0]

    # 3. Replay with override
    replay_res = await client.post(
        f"/api/runs/{run_id}/checkpoints/{target_cp['checkpoint_id']}/replay",
        json={"override_inputs": {"spec_notes": "Updated spec notes for replay"}},
    )
    assert replay_res.status_code == 200
    replayed_run = replay_res.json()
    assert replayed_run["run_id"] == run_id
    assert replayed_run["status"] in ("running", "waiting_approval", "completed")
