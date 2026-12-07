"""FastAPI Application entry point for Agentic Software Factory Studio."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.agents import router as agents_router
from app.api.skills import router as skills_router
from app.api.workflows import router as workflows_router
from app.api.runs import router as runs_router
from app.api.artifacts import router as artifacts_router
from app.api.mcp import router as mcp_router
from app.api.git import router as git_router
from app.api.tdd import router as tdd_router
from app.api.sandbox import router as sandbox_router
from app.api.cicd import router as cicd_router
from app.dependencies import checkpointer_provider, mcp_manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Auto-discover enabled MCP server tools on startup
    try:
        await mcp_manager.discover_all()
    except Exception as e:
        print(f"[Startup] MCP auto-discovery notice: {e}")
    yield
    await checkpointer_provider.close()


app = FastAPI(
    title="Agentic Software Factory Studio API",
    description="Control Plane and Runtime API for declarative multi-agent SDLC orchestration with LangGraph.",
    version="1.0.0",
    lifespan=lifespan,
)

# Enable CORS for local dev frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(workflows_router)
app.include_router(agents_router)
app.include_router(skills_router)
app.include_router(runs_router)
app.include_router(artifacts_router)
app.include_router(mcp_router)
app.include_router(git_router)
app.include_router(tdd_router)
app.include_router(sandbox_router)
app.include_router(cicd_router)


@app.get("/health")
@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "service": "agentic-software-factory-studio",
        "version": "1.0.0",
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
