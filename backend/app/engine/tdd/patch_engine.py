"""Secure, atomic patch engine with AST syntax validation, rollback and diff generation."""

import ast
import difflib
import json
import logging
import os
import re
from typing import Dict, List, Optional, Tuple

from app.schemas.tdd import (
    CodePatchOperation,
    CodePatchPlan,
    OperationResult,
    PatchAction,
    PatchExecutionResult,
    RollbackRequest,
    RollbackResult,
)

logger = logging.getLogger(__name__)


class PatchEngine:
    """Applies code patches atomiquement with syntax verification and rollback."""

    def __init__(self, default_base_dir: str = "."):
        self.default_base_dir = default_base_dir

    def _resolve_path(self, base_dir: str, rel_path: str) -> str:
        # Prevent directory traversal attacks
        base = os.path.abspath(base_dir)
        full = os.path.abspath(os.path.join(base, rel_path))
        if not full.startswith(base):
            raise ValueError(f"Path traversal detected: {rel_path} resolves outside {base}")
        return full

    def _generate_diff(self, original_text: str, modified_text: str, file_path: str) -> str:
        orig_lines = original_text.splitlines(keepends=True)
        mod_lines = modified_text.splitlines(keepends=True)
        diff = difflib.unified_diff(
            orig_lines,
            mod_lines,
            fromfile=f"a/{file_path}",
            tofile=f"b/{file_path}",
            lineterm="",
        )
        return "\n".join(diff)

    def _validate_syntax(self, file_path: str, content: str) -> Optional[str]:
        """Validates syntax of modified content before writing to disk."""
        if file_path.endswith(".py"):
            try:
                ast.parse(content, filename=file_path)
            except SyntaxError as e:
                return f"Python SyntaxError in {file_path}:{e.lineno}: {e.msg}"
        elif file_path.endswith(".json"):
            try:
                json.loads(content)
            except Exception as e:
                return f"JSON ParseError in {file_path}: {str(e)}"
        return None

    def _find_and_replace(self, original: str, old_string: str, new_string: str) -> Tuple[bool, str, Optional[str]]:
        """Finds old_string and replaces with new_string using exact then fuzzy matching."""
        if not old_string:
            return False, original, "old_string cannot be empty for patch action"

        # 1. Exact match
        occurrences = original.count(old_string)
        if occurrences == 1:
            modified = original.replace(old_string, new_string, 1)
            return True, modified, None
        elif occurrences > 1:
            return False, original, f"Ambiguous match: found {occurrences} occurrences of old_string"

        # 2. Normalized newline matching (\r\n vs \n)
        orig_norm = original.replace("\r\n", "\n")
        old_norm = old_string.replace("\r\n", "\n")
        new_norm = new_string.replace("\r\n", "\n")
        occurrences = orig_norm.count(old_norm)
        if occurrences == 1:
            modified = orig_norm.replace(old_norm, new_norm, 1)
            return True, modified, None
        elif occurrences > 1:
            return False, original, f"Ambiguous match after line-ending normalization: {occurrences} occurrences"

        # 3. Trailing-whitespace normalized line matching
        orig_lines = orig_norm.split("\n")
        old_lines = old_norm.split("\n")
        new_lines = new_norm.split("\n")

        # Trim trailing whitespace on old_lines
        trimmed_old = [line.rstrip() for line in old_lines]
        trimmed_orig = [line.rstrip() for line in orig_lines]

        # Scan for matching window
        window_size = len(trimmed_old)
        matching_indices = []
        for i in range(len(trimmed_orig) - window_size + 1):
            if trimmed_orig[i : i + window_size] == trimmed_old:
                matching_indices.append(i)

        if len(matching_indices) == 1:
            idx = matching_indices[0]
            # Replace lines idx through idx + window_size
            result_lines = orig_lines[:idx] + new_lines + orig_lines[idx + window_size :]
            return True, "\n".join(result_lines), None
        elif len(matching_indices) > 1:
            return False, original, f"Ambiguous match after whitespace trimming: {len(matching_indices)} occurrences"

        return False, original, "Target old_string could not be located in file"

    def execute_plan(self, plan: CodePatchPlan) -> PatchExecutionResult:
        """Atomically simulates, validates, and optionally applies the patch plan."""
        base_dir = plan.base_dir or self.default_base_dir
        operations_results: List[OperationResult] = []
        file_modifications: Dict[str, Tuple[Optional[str], Optional[str]]] = {}  # abs_path -> (original, new)
        syntax_errors: List[str] = []
        plan_failed = False

        # Phase 1: In-memory simulation and checks
        for op in plan.operations:
            try:
                abs_path = self._resolve_path(base_dir, op.file_path)
            except Exception as e:
                operations_results.append(
                    OperationResult(
                        file_path=op.file_path,
                        action=op.action,
                        success=False,
                        error=str(e),
                    )
                )
                plan_failed = True
                continue

            # Get current in-memory content or read from disk
            if abs_path in file_modifications:
                orig_content, current_content = file_modifications[abs_path]
            else:
                if os.path.exists(abs_path):
                    try:
                        with open(abs_path, "r", encoding="utf-8") as f:
                            orig_content = f.read()
                            current_content = orig_content
                    except Exception as e:
                        operations_results.append(
                            OperationResult(
                                file_path=op.file_path,
                                action=op.action,
                                success=False,
                                error=f"Failed reading file: {e}",
                            )
                        )
                        plan_failed = True
                        continue
                else:
                    orig_content = None
                    current_content = None

            # Handle Action
            if op.action == PatchAction.CREATE:
                new_content = op.content if op.content is not None else (op.new_string or "")
                diff = self._generate_diff(orig_content or "", new_content, op.file_path)
                file_modifications[abs_path] = (orig_content, new_content)
                operations_results.append(
                    OperationResult(
                        file_path=op.file_path,
                        action=op.action,
                        success=True,
                        diff=diff,
                        original_backup=orig_content,
                    )
                )

            elif op.action == PatchAction.DELETE:
                if orig_content is None:
                    operations_results.append(
                        OperationResult(
                            file_path=op.file_path,
                            action=op.action,
                            success=False,
                            error="Cannot delete file: file does not exist",
                        )
                    )
                    plan_failed = True
                else:
                    diff = self._generate_diff(current_content or "", "", op.file_path)
                    file_modifications[abs_path] = (orig_content, None)
                    operations_results.append(
                        OperationResult(
                            file_path=op.file_path,
                            action=op.action,
                            success=True,
                            diff=diff,
                            original_backup=orig_content,
                        )
                    )

            elif op.action == PatchAction.PATCH:
                if current_content is None:
                    operations_results.append(
                        OperationResult(
                            file_path=op.file_path,
                            action=op.action,
                            success=False,
                            error="Cannot patch: file does not exist",
                        )
                    )
                    plan_failed = True
                else:
                    old_str = op.old_string or ""
                    new_str = op.new_string or ""
                    ok, modified_content, err = self._find_and_replace(current_content, old_str, new_str)
                    if not ok:
                        operations_results.append(
                            OperationResult(
                                file_path=op.file_path,
                                action=op.action,
                                success=False,
                                error=err or "Match failure",
                            )
                        )
                        plan_failed = True
                    else:
                        diff = self._generate_diff(current_content, modified_content, op.file_path)
                        file_modifications[abs_path] = (orig_content, modified_content)
                        operations_results.append(
                            OperationResult(
                                file_path=op.file_path,
                                action=op.action,
                                success=True,
                                diff=diff,
                                original_backup=orig_content,
                            )
                        )

        # Phase 2: Syntax validation across all modified files
        if plan.validate_syntax:
            for abs_path, (_, final_content) in file_modifications.items():
                if final_content is not None:
                    rel_p = os.path.relpath(abs_path, os.path.abspath(base_dir))
                    err = self._validate_syntax(rel_p, final_content)
                    if err:
                        syntax_errors.append(err)
                        plan_failed = True

        # Phase 3: Atomic write or abort
        if plan_failed or syntax_errors:
            return PatchExecutionResult(
                plan_title=plan.title,
                success=False,
                dry_run=plan.dry_run,
                applied_count=0,
                total_count=len(plan.operations),
                operations=operations_results,
                syntax_valid=len(syntax_errors) == 0,
                syntax_errors=syntax_errors,
                message="Plan validation failed. No changes were written to disk.",
            )

        if plan.dry_run:
            return PatchExecutionResult(
                plan_title=plan.title,
                success=True,
                dry_run=True,
                applied_count=len(plan.operations),
                total_count=len(plan.operations),
                operations=operations_results,
                syntax_valid=True,
                syntax_errors=[],
                message="Dry-run successful. All operations and syntax checks validated.",
            )

        # Write to disk atomically
        written_paths: List[str] = []
        try:
            for abs_path, (orig, final_content) in file_modifications.items():
                if final_content is None:
                    if os.path.exists(abs_path):
                        os.remove(abs_path)
                        written_paths.append(abs_path)
                else:
                    os.makedirs(os.path.dirname(abs_path), exist_ok=True)
                    with open(abs_path, "w", encoding="utf-8") as f:
                        f.write(final_content)
                    written_paths.append(abs_path)
        except Exception as e:
            # Emergency rollback of written files
            logger.error(f"Error during disk write, initiating emergency rollback: {e}")
            for wp in written_paths:
                orig, _ = file_modifications[wp]
                if orig is None:
                    if os.path.exists(wp):
                        os.remove(wp)
                else:
                    with open(wp, "w", encoding="utf-8") as f:
                        f.write(orig)

            return PatchExecutionResult(
                plan_title=plan.title,
                success=False,
                dry_run=False,
                applied_count=0,
                total_count=len(plan.operations),
                operations=operations_results,
                syntax_valid=True,
                syntax_errors=[],
                message=f"Disk write error, rollback performed: {e}",
            )

        return PatchExecutionResult(
            plan_title=plan.title,
            success=True,
            dry_run=False,
            applied_count=len(plan.operations),
            total_count=len(plan.operations),
            operations=operations_results,
            syntax_valid=True,
            syntax_errors=[],
            message=f"Successfully applied {len(plan.operations)} operations across {len(file_modifications)} files.",
        )

    def rollback(self, req: RollbackRequest) -> RollbackResult:
        """Rolls back files to their original states using provided backups."""
        base_dir = req.base_dir or self.default_base_dir
        restored = []
        deleted = []
        errors = []

        for rel_path, orig_content in req.backups.items():
            try:
                abs_path = self._resolve_path(base_dir, rel_path)
                if orig_content is None:
                    # File was newly created -> delete it
                    if os.path.exists(abs_path):
                        os.remove(abs_path)
                        deleted.append(rel_path)
                else:
                    os.makedirs(os.path.dirname(abs_path), exist_ok=True)
                    with open(abs_path, "w", encoding="utf-8") as f:
                        f.write(orig_content)
                    restored.append(rel_path)
            except Exception as e:
                errors.append(f"Failed rolling back {rel_path}: {e}")

        return RollbackResult(
            success=len(errors) == 0,
            restored_files=restored,
            deleted_files=deleted,
            errors=errors,
        )
