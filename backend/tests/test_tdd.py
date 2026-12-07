"""Tests for TDD generation and safe atomic patch engine."""

import os
import tempfile
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.engine.tdd.patch_engine import PatchEngine
from app.engine.tdd.tdd_generator import TDDGenerator
from app.schemas.tdd import (
    CodePatchOperation,
    CodePatchPlan,
    PatchAction,
    RollbackRequest,
    TDDGenerationRequest,
)
from app.schemas.sdlc_outputs import TDDCodeDeliveryOutput


@pytest.fixture
def temp_repo():
    """Create a temporary directory simulating a target repo."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create a sample python file
        src_dir = os.path.join(tmpdir, "src")
        os.makedirs(src_dir, exist_ok=True)
        main_py = os.path.join(src_dir, "calc.py")
        with open(main_py, "w", encoding="utf-8") as f:
            f.write("def add(a: int, b: int) -> int:\n    return a + b\n")

        # Create a sample config.json
        cfg_json = os.path.join(tmpdir, "config.json")
        with open(cfg_json, "w", encoding="utf-8") as f:
            f.write('{\n  "version": "1.0.0"\n}\n')

        yield tmpdir


def test_patch_exact_match(temp_repo):
    engine = PatchEngine(default_base_dir=temp_repo)
    plan = CodePatchPlan(
        title="Add multiply function",
        base_dir=temp_repo,
        operations=[
            CodePatchOperation(
                file_path="src/calc.py",
                action=PatchAction.PATCH,
                old_string="def add(a: int, b: int) -> int:\n    return a + b\n",
                new_string="def add(a: int, b: int) -> int:\n    return a + b\n\n\ndef multiply(a: int, b: int) -> int:\n    return a * b\n",
            )
        ],
        dry_run=False,
    )

    result = engine.execute_plan(plan)
    assert result.success is True
    assert result.applied_count == 1
    assert result.syntax_valid is True

    # Verify file content on disk
    calc_path = os.path.join(temp_repo, "src", "calc.py")
    with open(calc_path, "r", encoding="utf-8") as f:
        content = f.read()
    assert "def multiply" in content


def test_patch_create_and_delete(temp_repo):
    engine = PatchEngine(default_base_dir=temp_repo)
    test_path = "tests/test_calc.py"

    # 1. Create file
    create_plan = CodePatchPlan(
        title="Create test file",
        base_dir=temp_repo,
        operations=[
            CodePatchOperation(
                file_path=test_path,
                action=PatchAction.CREATE,
                content="def test_add():\n    assert 1 + 1 == 2\n",
            )
        ],
    )
    res_create = engine.execute_plan(create_plan)
    assert res_create.success is True
    assert os.path.exists(os.path.join(temp_repo, test_path))

    # 2. Delete file
    delete_plan = CodePatchPlan(
        title="Delete test file",
        base_dir=temp_repo,
        operations=[
            CodePatchOperation(
                file_path=test_path,
                action=PatchAction.DELETE,
            )
        ],
    )
    res_delete = engine.execute_plan(delete_plan)
    assert res_delete.success is True
    assert not os.path.exists(os.path.join(temp_repo, test_path))


def test_patch_atomic_failure_on_syntax_error(temp_repo):
    engine = PatchEngine(default_base_dir=temp_repo)

    calc_path = os.path.join(temp_repo, "src", "calc.py")
    with open(calc_path, "r", encoding="utf-8") as f:
        original_content = f.read()

    # Plan with invalid syntax (missing colon / syntax error)
    invalid_plan = CodePatchPlan(
        title="Bad syntax patch",
        base_dir=temp_repo,
        operations=[
            CodePatchOperation(
                file_path="src/calc.py",
                action=PatchAction.PATCH,
                old_string="return a + b",
                new_string="return a + (invalid syntax def",
            )
        ],
        validate_syntax=True,
    )

    result = engine.execute_plan(invalid_plan)
    assert result.success is False
    assert result.syntax_valid is False
    assert len(result.syntax_errors) > 0

    # Ensure file was NOT modified on disk (atomic guarantee)
    with open(calc_path, "r", encoding="utf-8") as f:
        current_content = f.read()
    assert current_content == original_content


def test_patch_dry_run_simulation(temp_repo):
    engine = PatchEngine(default_base_dir=temp_repo)
    plan = CodePatchPlan(
        title="Dry run check",
        base_dir=temp_repo,
        operations=[
            CodePatchOperation(
                file_path="src/calc.py",
                action=PatchAction.PATCH,
                old_string="return a + b",
                new_string="return (a + b) # modified",
            )
        ],
        dry_run=True,
    )

    result = engine.execute_plan(plan)
    assert result.success is True
    assert result.dry_run is True
    assert result.operations[0].diff is not None
    assert "+    return (a + b) # modified" in result.operations[0].diff

    # Verify disk remained untouched
    calc_path = os.path.join(temp_repo, "src", "calc.py")
    with open(calc_path, "r", encoding="utf-8") as f:
        assert "# modified" not in f.read()


def test_patch_ambiguous_match_failure(temp_repo):
    engine = PatchEngine(default_base_dir=temp_repo)

    # Write duplicate lines
    dup_file = os.path.join(temp_repo, "dup.txt")
    with open(dup_file, "w") as f:
        f.write("target_line\ntarget_line\n")

    plan = CodePatchPlan(
        title="Ambiguous patch",
        base_dir=temp_repo,
        operations=[
            CodePatchOperation(
                file_path="dup.txt",
                action=PatchAction.PATCH,
                old_string="target_line",
                new_string="new_line",
            )
        ],
    )
    result = engine.execute_plan(plan)
    assert result.success is False
    assert result.operations[0].error is not None
    assert "Ambiguous match" in result.operations[0].error


def test_rollback(temp_repo):
    engine = PatchEngine(default_base_dir=temp_repo)
    new_file = "new_module.py"

    # Create a new file
    plan = CodePatchPlan(
        title="Create new file",
        base_dir=temp_repo,
        operations=[
            CodePatchOperation(
                file_path=new_file,
                action=PatchAction.CREATE,
                content="x = 10\n",
            )
        ],
    )
    res = engine.execute_plan(plan)
    assert res.success is True
    assert os.path.exists(os.path.join(temp_repo, new_file))

    # Rollback: since it was new, original_backup is None
    rollback_req = RollbackRequest(
        base_dir=temp_repo,
        backups={new_file: None},
    )
    rb_res = engine.rollback(rollback_req)
    assert rb_res.success is True
    assert not os.path.exists(os.path.join(temp_repo, new_file))


def test_tdd_delivery_to_patch_plan():
    delivery = TDDCodeDeliveryOutput(
        feature_name="Square Root",
        test_framework="pytest",
        test_file_path="tests/test_math.py",
        test_code="def test_sqrt(): assert sqrt(4) == 2\n",
        source_patches=[
            {
                "file_path": "src/calc.py",
                "action": "patch",
                "old_string": "def add",
                "new_string": "def sqrt(x): return x ** 0.5\n\ndef add",
            }
        ],
        explanation="Add sqrt function and test",
    )

    plan = TDDGenerator.delivery_to_patch_plan(delivery, base_dir="/fake/dir")
    assert plan.title == "TDD Implementation: Square Root"
    assert len(plan.operations) == 2
    assert plan.operations[0].action == PatchAction.CREATE
    assert plan.operations[0].file_path == "tests/test_math.py"
    assert plan.operations[1].action == PatchAction.PATCH
    assert plan.operations[1].file_path == "src/calc.py"


def test_tdd_api_endpoints(temp_repo):
    client = TestClient(app)

    # 1. Prompt template endpoint
    req_body = {
        "feature_name": "Auth Token Refresh",
        "specification": "Rotate JWT refresh tokens safely",
        "acceptance_criteria": ["Return 401 on expired refresh token", "Generate new token pair"],
        "target_framework": "pytest",
    }
    r = client.post("/api/tdd/prompt-template", json=req_body)
    assert r.status_code == 200
    assert "Auth Token Refresh" in r.json()["prompt"]

    # 2. Validate endpoint (dry run)
    plan_data = {
        "title": "API Test Plan",
        "base_dir": temp_repo,
        "operations": [
            {
                "file_path": "src/calc.py",
                "action": "patch",
                "old_string": "def add",
                "new_string": "def add_numbers",
            }
        ],
    }
    r_val = client.post("/api/tdd/validate", json=plan_data)
    assert r_val.status_code == 200
    assert r_val.json()["success"] is True
    assert r_val.json()["dry_run"] is True

    # 3. Apply endpoint
    r_apply = client.post("/api/tdd/apply", json=plan_data)
    assert r_apply.status_code == 200
    assert r_apply.json()["success"] is True

    # 4. From-delivery endpoint
    delivery_data = {
        "feature_name": "Division",
        "test_framework": "pytest",
        "test_file_path": "tests/test_div.py",
        "test_code": "def test_div(): pass\n",
        "source_patches": [],
        "explanation": "Added division",
    }
    r_plan = client.post("/api/tdd/from-delivery", json=delivery_data)
    assert r_plan.status_code == 200
    assert r_plan.json()["operations"][0]["file_path"] == "tests/test_div.py"
