"""Tests for Git Connector and API routes."""

import subprocess
from pathlib import Path
from typing import Any
import pytest
from fastapi.testclient import TestClient

from app.engine.git.connector import GitConnector
from app.main import app
from app.schemas.git import (
    GitBranchRequest,
    GitCloneRequest,
    GitCommitRequest,
    GitPullRequestCreate,
    GitPushRequest,
)


@pytest.fixture
def temp_git_workspace(tmp_path: Path):
    """Sets up a bare remote repo and a cloned local repo for isolated testing."""
    bare_dir = tmp_path / "remote.git"
    bare_dir.mkdir()
    subprocess.run(["git", "init", "--bare", str(bare_dir)], check=True, capture_output=True)

    # Initial clone to seed main branch
    init_dir = tmp_path / "init"
    subprocess.run(["git", "clone", str(bare_dir), str(init_dir)], check=True, capture_output=True)
    readme = init_dir / "README.md"
    readme.write_text("# Test Repo\n")
    subprocess.run(
        ["git", "-c", "user.name=Tester", "-c", "user.email=test@factory.dev", "add", "README.md"],
        cwd=str(init_dir),
        check=True,
    )
    subprocess.run(
        [
            "git",
            "-c",
            "user.name=Tester",
            "-c",
            "user.email=test@factory.dev",
            "commit",
            "-m",
            "initial commit",
        ],
        cwd=str(init_dir),
        check=True,
    )
    subprocess.run(["git", "push", "origin", "HEAD:main"], cwd=str(init_dir), check=True)

    return {
        "remote": str(bare_dir),
        "local": str(init_dir),
        "base_dir": tmp_path,
    }


@pytest.mark.asyncio
async def test_git_connector_status_real_repo():
    connector = GitConnector()
    # status on the ai-software-factory repository
    repo_path = str(Path(__file__).resolve().parent.parent.parent)
    status = await connector.get_status(repo_path)
    assert status.is_git_repo is True
    assert status.branch != ""
    assert status.last_commit_sha is not None


@pytest.mark.asyncio
async def test_git_connector_non_git_dir(tmp_path: Path):
    connector = GitConnector()
    status = await connector.get_status(str(tmp_path))
    assert status.is_git_repo is False
    assert status.branch == ""


@pytest.mark.asyncio
async def test_git_connector_clone_branch_commit_push(temp_git_workspace: dict[str, Any]):
    connector = GitConnector()
    target_dir = str(temp_git_workspace["base_dir"] / "agent_worktree")

    # 1. Clone
    clone_res = await connector.clone_repo(
        GitCloneRequest(
            repo_url=temp_git_workspace["remote"],
            target_dir=target_dir,
            branch="main",
        )
    )
    assert clone_res["success"] is True

    # Check status
    status = await connector.get_status(target_dir)
    assert status.is_git_repo is True
    assert status.branch == "main"
    assert status.clean is True

    # 2. Create feature branch
    branch_res = await connector.checkout_or_create_branch(
        GitBranchRequest(
            repo_path=target_dir,
            branch_name="feat/automated-patch",
            create_new=True,
        )
    )
    assert branch_res["success"] is True
    assert branch_res["action"] == "created_and_checked_out"

    # 3. Add a file and commit
    new_file = Path(target_dir) / "src" / "feature.py"
    new_file.parent.mkdir(parents=True, exist_ok=True)
    new_file.write_text("def hello(): return 'software factory'\n")

    commit_res = await connector.commit_changes(
        GitCommitRequest(
            repo_path=target_dir,
            message="feat: add feature module",
            files=["src/feature.py"],
            author_name="Software Factory Bot",
            author_email="bot@factory.local",
        )
    )
    assert commit_res["success"] is True
    assert commit_res["committed"] is True
    assert commit_res["commit_sha"] is not None

    # Status after commit
    post_status = await connector.get_status(target_dir)
    assert post_status.branch == "feat/automated-patch"
    assert post_status.clean is True

    # 4. Push
    push_res = await connector.push_branch(
        GitPushRequest(
            repo_path=target_dir,
            remote="origin",
            branch="feat/automated-patch",
        )
    )
    assert push_res["success"] is True
    assert push_res["branch"] == "feat/automated-patch"


@pytest.mark.asyncio
async def test_git_connector_create_pull_request(temp_git_workspace: dict[str, Any]):
    connector = GitConnector()
    pr_req = GitPullRequestCreate(
        repo_path=temp_git_workspace["local"],
        title="feat: autonomous PR delivery",
        body="This PR was prepared by the Factory delivery node.",
        source_branch="feat/automated-patch",
        target_branch="main",
        provider="github",
        labels=["automated", "sdlc"],
    )
    pr_res = await connector.create_pull_request(pr_req)
    assert pr_res.source_branch == "feat/automated-patch"
    assert pr_res.target_branch == "main"
    assert pr_res.title == "feat: autonomous PR delivery"
    assert "github.com" in pr_res.url


def test_git_api_endpoints():
    client = TestClient(app)

    # 1. Status endpoint
    this_repo = str(Path(__file__).resolve().parent.parent.parent)
    resp = client.get(f"/api/git/status?repo_path={this_repo}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["is_git_repo"] is True
    assert "branch" in data
    assert "clean" in data

    # 2. PR endpoint (mock mode fallback)
    pr_payload = {
        "repo_path": this_repo,
        "title": "chore: test PR endpoint",
        "body": "PR test from test suite",
        "source_branch": "feat/my-branch",
        "target_branch": "main",
        "provider": "github",
    }
    resp = client.post("/api/git/pr", json=pr_payload)
    assert resp.status_code == 200
    pr_data = resp.json()
    assert pr_data["title"] == "chore: test PR endpoint"
    assert pr_data["source_branch"] == "feat/my-branch"
    assert "url" in pr_data
