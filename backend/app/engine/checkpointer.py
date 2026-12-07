"""Checkpointer provider supporting MemorySaver, AsyncSqliteSaver, and AsyncPostgresSaver."""

import os
import asyncio
import logging
from typing import Any, Optional
from pathlib import Path

from langgraph.checkpoint.memory import MemorySaver

logger = logging.getLogger(__name__)


class CheckpointerProvider:
    """Manages LangGraph checkpointer lifecycles across SQLite, PostgreSQL, and Memory backends."""

    def __init__(
        self,
        backend_type: Optional[str] = None,
        sqlite_path: Optional[str] = None,
        postgres_url: Optional[str] = None,
    ):
        self.backend_type = (
            backend_type
            or os.environ.get("FACTORY_CHECKPOINTER_BACKEND", "sqlite")
        ).lower()
        self.sqlite_path = (
            sqlite_path
            or os.environ.get("FACTORY_CHECKPOINTER_SQLITE_PATH", ".storage/checkpoints.sqlite")
        )
        self.postgres_url = (
            postgres_url
            or os.environ.get("DATABASE_URL")
            or os.environ.get("FACTORY_CHECKPOINTER_POSTGRES_URL")
        )
        self._saver: Any = None
        self._context_manager: Any = None
        self._loop: Optional[asyncio.AbstractEventLoop] = None
        self._lock: Optional[asyncio.Lock] = None

    def _get_lock(self) -> asyncio.Lock:
        current_loop = asyncio.get_running_loop()
        if self._lock is None or self._loop is not current_loop:
            self._lock = asyncio.Lock()
        return self._lock

    async def get_saver(self) -> Any:
        """Returns the initialized checkpointer instance (MemorySaver, AsyncSqliteSaver, or AsyncPostgresSaver)."""
        current_loop = asyncio.get_running_loop()
        if self._saver is not None and self._loop is current_loop:
            return self._saver

        lock = self._get_lock()
        async with lock:
            if self._saver is not None and self._loop is current_loop:
                return self._saver

            self._loop = current_loop
            self._saver = None
            self._context_manager = None

            if self.backend_type == "postgres" and self.postgres_url:
                try:
                    from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
                    logger.info("Initializing AsyncPostgresSaver with PostgreSQL...")
                    self._context_manager = AsyncPostgresSaver.from_conn_string(self.postgres_url)
                    self._saver = await self._context_manager.__aenter__()
                    await self._saver.setup()
                    return self._saver
                except Exception as e:
                    logger.error(f"Failed to initialize AsyncPostgresSaver: {e}. Falling back to SQLite.")
                    self.backend_type = "sqlite"

            if self.backend_type == "sqlite":
                from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
                p = Path(self.sqlite_path)
                if not p.is_absolute():
                    # Resolve relative to repo root
                    base_dir = Path(__file__).resolve().parent.parent.parent
                    p = base_dir / p
                p.parent.mkdir(parents=True, exist_ok=True)
                logger.info(f"Initializing AsyncSqliteSaver at {p}...")
                self._context_manager = AsyncSqliteSaver.from_conn_string(str(p))
                self._saver = await self._context_manager.__aenter__()
                return self._saver

            # Fallback to MemorySaver
            logger.info("Using in-memory MemorySaver...")
            self._saver = MemorySaver()
            return self._saver

    async def close(self) -> None:
        """Close checkpointer resources cleanly."""
        async with self._lock:
            if self._context_manager is not None:
                try:
                    await self._context_manager.__aexit__(None, None, None)
                except Exception as e:
                    logger.warning(f"Error closing checkpointer context manager: {e}")
                self._context_manager = None
            self._saver = None
