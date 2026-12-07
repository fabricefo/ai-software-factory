"""Git and Forge models for automated branching, committing, and Pull/Merge Requests."""

from typing import Any, Literal
from pydantic import BaseModel, Field

GitProvider = Literal["github", "gitlab", "local"]


class GitRepoStatus(BaseModel):
    """Current Git repository working tree and HEAD status."""

    repo_path: str
    branch: str
    is_git_repo: bool = True
    clean: bool = True
    ahead: int = 0
    behind: int = 0
    staged_files: list[str] = Field(default_factory=list)
    unstaged_files: list[str] = Field(default_factory=list)
    untracked_files: list[str] = Field(default_factory=list)
    last_commit_sha: str | None = None
    last_commit_message: str | None = None
    remotes: dict[str, str] = Field(default_factory=dict)


class GitCloneRequest(BaseModel):
    """Request to clone a remote git repository."""

    repo_url: str = Field(..., description="Repository URL (https or ssh)")
    target_dir: str = Field(..., description="Target directory path")
    branch: str | None = Field(default=None, description="Optional branch or tag to checkout")
    depth: int | None = Field(default=None, description="Optional shallow clone depth (e.g. 1)")


class GitBranchRequest(BaseModel):
    """Request to create or switch to a branch."""

    repo_path: str = Field(..., description="Path to the git repository")
    branch_name: str = Field(..., description="Target branch name")
    create_new: bool = Field(default=True, description="Create branch if it does not exist")
    from_branch: str | None = Field(default=None, description="Base branch to branch off from")


class GitCommitRequest(BaseModel):
    """Request to stage files and make a conventional commit."""

    repo_path: str = Field(..., description="Path to the git repository")
    message: str = Field(..., description="Conventional commit message")
    files: list[str] | None = Field(
        default=None,
        description="List of file paths relative to repo_path to stage. None means stage all modified/untracked.",
    )
    author_name: str = Field(default="AI Software Factory", description="Commit author name")
    author_email: str = Field(default="factory@local.dev", description="Commit author email")


class GitPushRequest(BaseModel):
    """Request to push a branch to a remote."""

    repo_path: str = Field(..., description="Path to the git repository")
    remote: str = Field(default="origin", description="Remote name")
    branch: str | None = Field(default=None, description="Branch to push (defaults to current branch)")
    set_upstream: bool = Field(default=True, description="Pass -u/--set-upstream")
    force: bool = Field(default=False, description="Force push with lease")


class GitPullRequestCreate(BaseModel):
    """Request to create a Pull Request (GitHub) or Merge Request (GitLab)."""

    repo_path: str = Field(..., description="Path to the git repository")
    title: str = Field(..., description="PR / MR title")
    body: str = Field(default="", description="PR description in Markdown")
    source_branch: str = Field(..., description="Source / feature branch")
    target_branch: str = Field(default="main", description="Target base branch")
    provider: GitProvider = Field(default="github", description="Remote forge provider")
    draft: bool = Field(default=False, description="Open as draft PR")
    labels: list[str] = Field(default_factory=list, description="Labels to attach")
    reviewers: list[str] = Field(default_factory=list, description="Requested reviewers")


class GitPullRequestResult(BaseModel):
    """Result of PR / MR creation."""

    id: str | int | None = None
    number: int | None = None
    url: str
    title: str
    source_branch: str
    target_branch: str
    state: str = "open"
    provider: GitProvider = "github"
    mock: bool = False
    details: dict[str, Any] = Field(default_factory=dict)
