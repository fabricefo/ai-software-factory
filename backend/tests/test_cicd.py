"""Tests for CI/CD Connectors (GitHub Actions, Jenkins, SonarQube)."""

import pytest
from httpx import ASGITransport, AsyncClient

from app.engine.artifact_manager import ArtifactManager
from app.engine.cicd import CICDManager, GitHubActionsConnector, JenkinsConnector, SonarQubeConnector
from app.main import app
from app.schemas.artifact import ArtifactType
from app.schemas.cicd import (
    CIProvider,
    PipelineStatus,
    PipelineTriggerRequest,
)


@pytest.mark.asyncio
async def test_github_actions_connector():
    connector = GitHubActionsConnector()
    status = await connector.check_status()
    assert status.provider == CIProvider.GITHUB_ACTIONS
    assert status.available is True

    # Trigger simulation run
    req = PipelineTriggerRequest(
        provider=CIProvider.GITHUB_ACTIONS,
        repo_or_project="owner/sample-repo",
        ref_or_branch="main",
        workflow_or_job="ci.yml",
    )
    run = await connector.trigger(req)
    assert run.provider == CIProvider.GITHUB_ACTIONS
    assert run.id.startswith("gha-")
    assert run.status == PipelineStatus.IN_PROGRESS

    # Check status
    updated_run = await connector.get_status(run.id, "owner/sample-repo")
    assert updated_run.status == PipelineStatus.SUCCESS
    assert updated_run.conclusion == "success"

    # Get logs
    logs = await connector.get_logs(run.id, "owner/sample-repo")
    assert "GitHub Actions Run" in logs.logs
    assert run.id in logs.logs

    # Cancel simulation
    cancel_res = await connector.cancel(run.id, "owner/sample-repo")
    assert cancel_res is True
    cancelled_run = await connector.get_status(run.id, "owner/sample-repo")
    assert cancelled_run.status == PipelineStatus.CANCELLED


@pytest.mark.asyncio
async def test_jenkins_connector():
    connector = JenkinsConnector()
    status = await connector.check_status()
    assert status.provider == CIProvider.JENKINS
    assert status.available is True

    req = PipelineTriggerRequest(
        provider=CIProvider.JENKINS,
        repo_or_project="sample-backend-job",
        parameters={"ENV": "staging"},
    )
    run = await connector.trigger(req)
    assert run.provider == CIProvider.JENKINS
    assert run.id.startswith("build-#")
    assert run.status == PipelineStatus.IN_PROGRESS

    # Check status
    updated_run = await connector.get_status(run.id, "sample-backend-job")
    assert updated_run.status == PipelineStatus.SUCCESS

    # Get logs
    logs = await connector.get_logs(run.id, "sample-backend-job")
    assert "Started by user AI-Software-Factory-Studio" in logs.logs

    # Cancel
    cancel_res = await connector.cancel(run.id, "sample-backend-job")
    assert cancel_res is True


@pytest.mark.asyncio
async def test_sonarqube_connector():
    connector = SonarQubeConnector()
    status = await connector.check_status()
    assert status.provider == CIProvider.SONARQUBE
    assert status.available is True

    qg = await connector.get_quality_gate(project_key="ai-software-factory")
    assert qg.project_key == "ai-software-factory"
    assert qg.passed is True
    assert qg.status == "OK"
    assert len(qg.metrics) > 0
    metric_names = [m.metric for m in qg.metrics]
    assert "coverage" in metric_names
    assert "bugs" in metric_names


@pytest.mark.asyncio
async def test_cicd_manager_orchestration(tmp_path):
    artifacts_dir = tmp_path / "artifacts"
    artifacts_dir.mkdir()
    art_mgr = ArtifactManager(storage_dir=str(artifacts_dir))

    manager = CICDManager(artifact_manager=art_mgr)
    statuses = await manager.get_providers_status()
    assert len(statuses) == 3

    # Trigger with artifact persistence
    req = PipelineTriggerRequest(
        provider=CIProvider.GITHUB_ACTIONS,
        repo_or_project="owner/test-repo",
        ref_or_branch="feature/x",
        run_id="run-test-123",
        create_artifact=True,
    )
    run = await manager.trigger_pipeline(req)
    assert run.id.startswith("gha-")

    # Verify artifact created
    arts = art_mgr.list_artifacts(run_id="run-test-123")
    assert len(arts) == 1
    assert arts[0].artifact_type == ArtifactType.DEPLOYMENT_MANIFEST

    # Test SonarQube quality gate artifact
    qg = await manager.get_sonarqube_quality_gate(
        project_key="demo-app",
        run_id="run-test-123",
        create_artifact=True,
    )
    assert qg.passed is True
    arts2 = art_mgr.list_artifacts(run_id="run-test-123")
    assert len(arts2) == 2


@pytest.mark.asyncio
async def test_cicd_api_endpoints():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        # 1. Status
        res = await ac.get("/api/cicd/status")
        assert res.status_code == 200
        data = res.json()
        assert len(data) == 3
        providers = [p["provider"] for p in data]
        assert "github_actions" in providers
        assert "jenkins" in providers
        assert "sonarqube" in providers

        # 2. Trigger
        trigger_payload = {
            "provider": "github_actions",
            "repo_or_project": "test-org/api",
            "ref_or_branch": "main",
            "workflow_or_job": "build.yml",
            "parameters": {},
            "create_artifact": False,
        }
        res_trigger = await ac.post("/api/cicd/trigger", json=trigger_payload)
        assert res_trigger.status_code == 200
        run_info = res_trigger.json()
        run_id = run_info["id"]
        assert run_info["provider"] == "github_actions"

        # 3. Status of run
        res_status = await ac.get(
            f"/api/cicd/pipeline/github_actions/{run_id}",
            params={"repo_or_project": "test-org/api"},
        )
        assert res_status.status_code == 200
        assert res_status.json()["id"] == run_id

        # 4. Logs of run
        res_logs = await ac.get(
            f"/api/cicd/pipeline/github_actions/{run_id}/logs",
            params={"repo_or_project": "test-org/api"},
        )
        assert res_logs.status_code == 200
        assert "GitHub Actions Run" in res_logs.json()["logs"]

        # 5. Cancel run
        res_cancel = await ac.post(
            f"/api/cicd/pipeline/github_actions/{run_id}/cancel",
            json={"repo_or_project": "test-org/api"},
        )
        assert res_cancel.status_code == 200
        assert res_cancel.json()["cancelled"] is True

        # 6. SonarQube Quality Gate
        res_qg = await ac.get(
            "/api/cicd/sonarqube/quality-gate",
            params={"project_key": "test-project"},
        )
        assert res_qg.status_code == 200
        qg_json = res_qg.json()
        assert qg_json["passed"] is True
        assert len(qg_json["metrics"]) > 0
