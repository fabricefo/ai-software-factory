"""Git and Forge connector engine.

Provides async Git CLI execution and forge integration (GitHub API / gh CLI, GitLab API)
with robust error handling and offline fallback.
"""

from __future__ import annotations

import asyncio
import os
import re
import shutil
from pathlib import Path
from typing import Any
import httpx

from app.schemas.git import (
    GitBranchRequest,
    GitCloneRequest,
    GitCommitRequest,
    GitPullRequestCreate,
    GitPullRequestResult,
    GitPushRequest,
    GitRepoStatus,
)


class GitConnector:
    """Manages Git operations and forge PR/MR lifecycles."""

    def __init__(self, default_workdir: str | None = None) -> None:
        self.default_workdir = default_workdir or os.getcwd()

    async def run_git_command(
        self,
        args: list[str],
        cwd: str | None = None,
        timeout: float = 60.0,
    ) -> tuple[int, str, str]:
        """Execute a git CLI command asynchronously without shell interpretation."""
        workdir = cwd or self.default_workdir
        proc: asyncio.subprocess.Process | None = None
        try:
            proc = await asyncio.create_subprocess_exec(
                "git",
                *args,
                cwd=workdir,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout_b, stderr_b = await asyncio.wait_for(proc.communicate(), timeout=timeout)
            return (
                proc.returncode if proc.returncode is not None else 1,
                stdout_b.decode("utf-8", errors="replace").strip(),
                stderr_b.decode("utf-8", errors="replace").strip(),
            )
        except asyncio.TimeoutError:
            if proc is not None and proc.returncode is None:
                try:
                    proc.kill()
                except ProcessLookupError:
                    pass
            return 124, "", f"Command timed out after {timeout}s: git {' '.join(args)}"
        except Exception as exc:
            return 1, "", str(exc)

    async def get_status(self, repo_path: str) -> GitRepoStatus:
        """Inspect working tree, active branch, ahead/behind, and remotes."""
        path = Path(repo_path).resolve()
        if not path.is_dir() or not (path / ".git").exists():
            return GitRepoStatus(
                repo_path=str(path),
                branch="",
                is_git_repo=False,
                clean=True,
            )

        # 1. Active branch
        rc, branch, _ = await self.run_git_command(["rev-parse", "--abbrev-ref", "HEAD"], cwd=str(path))
        if rc != 0:
            branch = "HEAD"

        # 2. Last commit sha & message
        rc, last_sha, _ = await self.run_git_command(["rev-parse", "HEAD"], cwd=str(path))
        last_sha = last_sha if rc == 0 else None

        rc, last_msg, _ = await self.run_git_command(["log", "-1", "--pretty=%B"], cwd=str(path))
        last_msg = last_msg.strip() if rc == 0 else None

        # 3. Porcelain status
        rc, status_out, _ = await self.run_git_command(["status", "--porcelain=v1"], cwd=str(path))
        staged: list[str] = []
        unstaged: list[str] = []
        untracked: list[str] = []

        if rc == 0 and status_out:
            for line in status_out.splitlines():
                if len(line) < 3:
                    continue
                code_x = line[0]
                code_y = line[1]
                file_rel = line[3:].strip()
                if " -> " in file_rel:
                    file_rel = file_rel.split(" -> ")[1].strip()

                if code_x in ("A", "M", "D", "R", "C"):
                    staged.append(file_rel)
                if code_y in ("M", "D"):
                    unstaged.append(file_rel)
                if code_x == "?" and code_y == "?":
                    untracked.append(file_rel)

        # 4. Remotes
        rc, remotes_out, _ = await self.run_git_command(["remote", "-v"], cwd=str(path))
        remotes_dict: dict[str, str] = {}
        if rc == 0 and remotes_out:
            for line in remotes_out.splitlines():
                parts = line.split()
                if len(parts) >= 2 and "(push)" in line:
                    remotes_dict[parts[0]] = parts[1]
                elif len(parts) >= 2 and parts[0] not in remotes_dict:
                    remotes_dict[parts[0]] = parts[1]

        # 5. Ahead / Behind
        ahead = 0
        behind = 0
        rc, count_out, _ = await self.run_git_command(
            ["rev-list", "--left-right", "--count", f"@{'{u}'}...HEAD"], cwd=str(path)
        )
        if rc == 0 and count_out:
            try:
                parts = count_out.split()
                if len(parts) == 2:
                    behind = int(parts[0])
                    ahead = int(parts[1])
            except ValueError:
                pass

        return GitRepoStatus(
            repo_path=str(path),
            branch=branch,
            is_git_repo=True,
            clean=len(staged) == 0 and len(unstaged) == 0 and len(untracked) == 0,
            ahead=ahead,
            behind=behind,
            staged_files=staged,
            unstaged_files=unstaged,
            untracked_files=untracked,
            last_commit_sha=last_sha,
            last_commit_message=last_msg,
            remotes=remotes_dict,
        )

    async def clone_repo(self, req: GitCloneRequest) -> dict[str, Any]:
        """Clone a remote git repository into a destination directory."""
        target_path = Path(req.target_dir).resolve()
        if target_path.exists() and any(target_path.iterdir()):
            raise ValueError(f"Target directory '{target_path}' is not empty.")

        target_path.parent.mkdir(parents=True, exist_ok=True)

        args = ["clone"]
        if req.depth:
            args.extend(["--depth", str(req.depth)])
        if req.branch:
            args.extend(["--branch", req.branch])
        args.extend([req.repo_url, str(target_path)])

        rc, stdout, stderr = await self.run_git_command(args, cwd=str(target_path.parent))
        if rc != 0:
            raise RuntimeError(f"Git clone failed (exit {rc}): {stderr or stdout}")

        status = await self.get_status(str(target_path))
        return {
            "success": True,
            "target_dir": str(target_path),
            "branch": status.branch,
            "commit": status.last_commit_sha,
        }

    async def checkout_or_create_branch(self, req: GitBranchRequest) -> dict[str, Any]:
        """Create a new branch or switch to an existing branch."""
        path = Path(req.repo_path).resolve()
        if not (path / ".git").exists():
            raise ValueError(f"Path '{path}' is not a git repository.")

        # Check if branch exists
        rc, _, _ = await self.run_git_command(["rev-parse", "--verify", req.branch_name], cwd=str(path))
        branch_exists = (rc == 0)

        if branch_exists:
            rc, stdout, stderr = await self.run_git_command(["checkout", req.branch_name], cwd=str(path))
            action = "checked_out"
        elif req.create_new:
            args = ["checkout", "-b", req.branch_name]
            if req.from_branch:
                args.append(req.from_branch)
            rc, stdout, stderr = await self.run_git_command(args, cwd=str(path))
            action = "created_and_checked_out"
        else:
            raise ValueError(f"Branch '{req.branch_name}' does not exist and create_new is False.")

        if rc != 0:
            raise RuntimeError(f"Branch switch failed (exit {rc}): {stderr or stdout}")

        return {
            "success": True,
            "branch": req.branch_name,
            "action": action,
            "output": stdout or stderr,
        }

    async def commit_changes(self, req: GitCommitRequest) -> dict[str, Any]:
        """Stage files and create a git commit with author override."""
        path = Path(req.repo_path).resolve()
        if not (path / ".git").exists():
            raise ValueError(f"Path '{path}' is not a git repository.")

        # Stage files
        if req.files:
            for f in req.files:
                f_path = Path(f)
                # Ensure no directory traversal outside repository
                resolved = (path / f_path).resolve()
                if not resolved.is_relative_to(path):
                    raise ValueError(f"File path '{f}' traverses outside repo root.")
                rc, _, stderr = await self.run_git_command(["add", "--", f], cwd=str(path))
                if rc != 0:
                    raise RuntimeError(f"Failed to stage file '{f}': {stderr}")
        else:
            rc, _, stderr = await self.run_git_command(["add", "-A"], cwd=str(path))
            if rc != 0:
                raise RuntimeError(f"Failed to stage all changes: {stderr}")

        # Check if anything is staged
        rc, status_out, _ = await self.run_git_command(["diff", "--cached", "--quiet"], cwd=str(path))
        if rc == 0:
            return {
                "success": True,
                "committed": False,
                "message": "Working tree clean, nothing to commit.",
                "commit_sha": None,
            }

        # Commit with author
        commit_args = [
            "-c",
            f"user.name={req.author_name}",
            "-c",
            f"user.email={req.author_email}",
            "commit",
            "-m",
            req.message,
        ]
        rc, stdout, stderr = await self.run_git_command(commit_args, cwd=str(path))
        if rc != 0:
            raise RuntimeError(f"Commit failed (exit {rc}): {stderr or stdout}")

        rc, sha, _ = await self.run_git_command(["rev-parse", "HEAD"], cwd=str(path))
        return {
            "success": True,
            "committed": True,
            "commit_sha": sha if rc == 0 else "unknown",
            "message": req.message,
            "details": stdout,
        }

    async def push_branch(self, req: GitPushRequest) -> dict[str, Any]:
        """Push branch to remote repository."""
        path = Path(req.repo_path).resolve()
        if not (path / ".git").exists():
            raise ValueError(f"Path '{path}' is not a git repository.")

        status = await self.get_status(str(path))
        branch = req.branch or status.branch
        if not branch:
            raise ValueError("No active branch to push.")

        args = ["push"]
        if req.set_upstream:
            args.extend(["-u", req.remote, branch])
        else:
            args.extend([req.remote, branch])

        if req.force:
            args.append("--force-with-lease")

        rc, stdout, stderr = await self.run_git_command(args, cwd=str(path))
        if rc != 0:
            raise RuntimeError(f"Push failed (exit {rc}): {stderr or stdout}")

        return {
            "success": True,
            "remote": req.remote,
            "branch": branch,
            "output": stdout or stderr,
        }

    async def create_pull_request(self, req: GitPullRequestCreate) -> GitPullRequestResult:
        """Create a Pull Request (GitHub) or Merge Request (GitLab).

        Attempts CLI `gh pr create` or forge REST APIs; falls back to offline/mock
        when unauthenticated or running in an isolated environment.
        """
        path = Path(req.repo_path).resolve()
        status = await self.get_status(str(path))
        remote_url = status.remotes.get("origin", "")

        # Parse owner and repo
        owner_repo = self._parse_repo_slug(remote_url)
        github_token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        gitlab_token = os.environ.get("GITLAB_TOKEN")

        if req.provider == "github":
            # 1. Try gh CLI first if installed
            if shutil.which("gh") and github_token:
                try:
                    cli_args = [
                        "gh",
                        "pr",
                        "create",
                        "--title",
                        req.title,
                        "--body",
                        req.body,
                        "--head",
                        req.source_branch,
                        "--base",
                        req.target_branch,
                    ]
                    if req.draft:
                        cli_args.append("--draft")
                    for lbl in req.labels:
                        cli_args.extend(["--label", lbl])
                    for rev in req.reviewers:
                        cli_args.extend(["--reviewer", rev])

                    proc = await asyncio.create_subprocess_exec(
                        *cli_args,
                        cwd=str(path),
                        stdout=asyncio.subprocess.PIPE,
                        stderr=asyncio.subprocess.PIPE,
                    )
                    stdout_b, stderr_b = await asyncio.wait_for(proc.communicate(), timeout=30.0)
                    out = stdout_b.decode("utf-8", errors="replace").strip()
                    if proc.returncode == 0 and out.startswith("http"):
                        # Extract PR number from url e.g. https://github.com/org/repo/pull/12
                        match = re.search(r"/pull/(\d+)", out)
                        pr_num = int(match.group(1)) if match else None
                        return GitPullRequestResult(
                            id=pr_num,
                            number=pr_num,
                            url=out,
                            title=req.title,
                            source_branch=req.source_branch,
                            target_branch=req.target_branch,
                            state="open",
                            provider="github",
                            mock=False,
                            details={"method": "gh_cli", "raw": out},
                        )
                except Exception:
                    pass  # Fallback to REST API

            # 2. Try GitHub REST API
            if github_token and owner_repo:
                try:
                    api_url = f"https://api.github.com/repos/{owner_repo}/pulls"
                    headers = {
                        "Authorization": f"Bearer {github_token}",
                        "Accept": "application/vnd.github+json",
                        "X-GitHub-Api-Version": "2022-11-28",
                    }
                    payload: dict[str, Any] = {
                        "title": req.title,
                        "body": req.body,
                        "head": req.source_branch,
                        "base": req.target_branch,
                        "draft": req.draft,
                    }
                    async with httpx.AsyncClient(timeout=15.0) as client:
                        resp = await client.post(api_url, json=payload, headers=headers)
                        if resp.status_code in (200, 201):
                            data = resp.json()
                            return GitPullRequestResult(
                                id=data.get("id"),
                                number=data.get("number"),
                                url=data.get("html_url", ""),
                                title=data.get("title", req.title),
                                source_branch=req.source_branch,
                                target_branch=req.target_branch,
                                state=data.get("state", "open"),
                                provider="github",
                                mock=False,
                                details=data,
                            )
                except Exception:
                    pass  # Fallback to mock

            # 3. Deterministic Mock Fallback for local / isolated dev
            repo_display = owner_repo or "fabricefo/ai-software-factory"
            mock_num = 42
            mock_url = f"https://github.com/{repo_display}/pull/{mock_num}"
            return GitPullRequestResult(
                id=mock_num,
                number=mock_num,
                url=mock_url,
                title=req.title,
                source_branch=req.source_branch,
                target_branch=req.target_branch,
                state="open",
                provider="github",
                mock=True,
                details={
                    "notice": "Mock PR generated (no valid GITHUB_TOKEN or offline environment)",
                    "repo": repo_display,
                    "labels": req.labels,
                    "reviewers": req.reviewers,
                },
            )

        elif req.provider == "gitlab":
            if gitlab_token and owner_repo:
                try:
                    # gitlab project id is url-encoded path
                    project_encoded = owner_repo.replace("/", "%2F")
                    api_url = f"https://gitlab.com/api/v4/projects/{project_encoded}/merge_requests"
                    headers = {
                        "PRIVATE-TOKEN": gitlab_token,
                    }
                    payload = {
                        "source_branch": req.source_branch,
                        "target_branch": req.target_branch,
                        "title": req.title,
                        "description": req.body,
                    }
                    async with httpx.AsyncClient(timeout=15.0) as client:
                        resp = await client.post(api_url, json=payload, headers=headers)
                        if resp.status_code in (200, 201):
                            data = resp.json()
                            return GitPullRequestResult(
                                id=data.get("id"),
                                number=data.get("iid"),
                                url=data.get("web_url", ""),
                                title=data.get("title", req.title),
                                source_branch=req.source_branch,
                                target_branch=req.target_branch,
                                state="opened",
                                provider="gitlab",
                                mock=False,
                                details=data,
                            )
                except Exception:
                    pass

            repo_display = owner_repo or "group/project"
            mock_num = 101
            mock_url = f"https://gitlab.com/{repo_display}/-/merge_requests/{mock_num}"
            return GitPullRequestResult(
                id=mock_num,
                number=mock_num,
                url=mock_url,
                title=req.title,
                source_branch=req.source_branch,
                target_branch=req.target_branch,
                state="opened",
                provider="gitlab",
                mock=True,
                details={"notice": "Mock MR generated (no valid GITLAB_TOKEN)"},
            )

        raise ValueError(f"Unsupported provider: {req.provider}")

    def _parse_repo_slug(self, remote_url: str) -> str | None:
        """Extract 'owner/repo' from https or ssh git remotes."""
        if not remote_url:
            return None
        # Handle SSH: git@github.com:owner/repo.git
        ssh_match = re.search(r"[:/]([^/]+/[^/]+?)(?:\.git)?$", remote_url)
        if ssh_match:
            slug = ssh_match.group(1)
            return slug.removesuffix(".git")
        return None
