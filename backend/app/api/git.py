"""REST API endpoints for Git operations and Forge (GitHub/GitLab) PR/MRs."""

from fastapi import APIRouter, Depends, HTTPException, Query
from app.dependencies import get_git_connector
from app.engine.git import GitConnector
from app.schemas.git import (
    GitBranchRequest,
    GitCloneRequest,
    GitCommitRequest,
    GitPullRequestCreate,
    GitPullRequestResult,
    GitPushRequest,
    GitRepoStatus,
)

router = APIRouter(prefix="/api/git", tags=["git"])


@router.get("/status", response_model=GitRepoStatus)
async def get_repo_status(
    repo_path: str = Query(..., description="Path to git repository"),
    git: GitConnector = Depends(get_git_connector),
) -> GitRepoStatus:
    """Get the Git working tree, active branch, ahead/behind counts, and status."""
    try:
        return await git.get_status(repo_path)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.post("/clone")
async def clone_repository(
    request: GitCloneRequest,
    git: GitConnector = Depends(get_git_connector),
):
    """Clone a remote repository into a target directory."""
    try:
        return await git.clone_repo(request)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.post("/branch")
async def create_or_checkout_branch(
    request: GitBranchRequest,
    git: GitConnector = Depends(get_git_connector),
):
    """Create a new branch or checkout an existing branch."""
    try:
        return await git.checkout_or_create_branch(request)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.post("/commit")
async def commit_changes(
    request: GitCommitRequest,
    git: GitConnector = Depends(get_git_connector),
):
    """Stage files and create a conventional commit."""
    try:
        return await git.commit_changes(request)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.post("/push")
async def push_branch(
    request: GitPushRequest,
    git: GitConnector = Depends(get_git_connector),
):
    """Push local branch to remote repository."""
    try:
        return await git.push_branch(request)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.post("/pr", response_model=GitPullRequestResult)
async def create_pull_request(
    request: GitPullRequestCreate,
    git: GitConnector = Depends(get_git_connector),
) -> GitPullRequestResult:
    """Open a Pull Request on GitHub or Merge Request on GitLab."""
    try:
        return await git.create_pull_request(request)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
