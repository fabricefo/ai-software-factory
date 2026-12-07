"""TDD generation helper that transforms requirements into tests and executable patch plans."""

import os
from typing import Any, Dict, List, Optional

from app.schemas.sdlc_outputs import TDDCodeDeliveryOutput
from app.schemas.tdd import CodePatchOperation, CodePatchPlan, PatchAction


class TDDGenerator:
    """Prepares TDD prompt contracts and converts deliverables into executable patch plans."""

    @staticmethod
    def build_tdd_prompt_template(
        feature_name: str,
        specification: str,
        acceptance_criteria: List[str],
        test_framework: str = "pytest",
        target_files: Optional[List[str]] = None,
    ) -> str:
        """Constructs an engineering prompt enforcing test-first development and targeted patches."""
        ac_lines = "\n".join(f"- {ac}" for ac in acceptance_criteria) if acceptance_criteria else "- None specified"
        target_files_hint = ", ".join(target_files) if target_files else "determined by architecture"

        prompt = f"""## TDD Development Protocol: {feature_name}

You are an expert TDD Software Engineer. Your mandate is to implement the specified feature following strict Test-Driven Development principles:
1. **Tests First**: Produce complete, runnable, deterministic unit and integration tests covering all acceptance criteria.
2. **Minimal Implementation**: Produce the minimal required code to make all tests pass cleanly.
3. **Targeted Patches**: Do NOT hallucinate or rewrite entire untouched files. Use targeted patches with exact `old_string` and `new_string`, or full `content` only for newly created files.

### Feature Specification:
{specification}

### Acceptance Criteria:
{ac_lines}

### Technical Context:
- Target Test Framework: `{test_framework}`
- Target Files: `{target_files_hint}`

### Deliverable Requirements:
Your output must conform to `TDDCodeDeliveryOutput`:
- `feature_name`: "{feature_name}"
- `test_framework`: "{test_framework}"
- `test_file_path`: Relative path of the test suite (e.g. `tests/test_{feature_name.lower().replace(' ', '_')}.py`)
- `test_code`: Complete runnable test source code.
- `source_patches`: List of targeted operations. Each item must have:
  - `file_path`: relative file path
  - `action`: "create" | "patch"
  - `old_string`: (for action="patch") exact code block being replaced
  - `new_string`: (for action="patch") replacement code
  - `content`: (for action="create") full new file content
- `explanation`: Concise technical rationale.
"""
        return prompt

    @staticmethod
    def delivery_to_patch_plan(
        delivery: TDDCodeDeliveryOutput,
        base_dir: str = ".",
        dry_run: bool = False,
    ) -> CodePatchPlan:
        """Converts a TDDCodeDeliveryOutput into an executable CodePatchPlan."""
        operations: List[CodePatchOperation] = []

        # 1. Add test suite creation operation
        operations.append(
            CodePatchOperation(
                file_path=delivery.test_file_path,
                action=PatchAction.CREATE,
                content=delivery.test_code,
            )
        )

        # 2. Add source patch operations
        for p in delivery.source_patches:
            action_str = str(p.get("action", "patch")).lower()
            action = PatchAction(action_str) if action_str in ["create", "patch", "delete"] else PatchAction.PATCH
            operations.append(
                CodePatchOperation(
                    file_path=p.get("file_path", ""),
                    action=action,
                    old_string=p.get("old_string"),
                    new_string=p.get("new_string"),
                    content=p.get("content"),
                )
            )

        return CodePatchPlan(
            title=f"TDD Implementation: {delivery.feature_name}",
            description=delivery.explanation,
            base_dir=base_dir,
            operations=operations,
            dry_run=dry_run,
            validate_syntax=True,
        )
