"""Artifact Manager for storing, retrieving, and inspecting deliverables."""

import json
import os
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.schemas.artifact import Artifact, ArtifactMetadata, ArtifactType


class ArtifactManager:
    """Manages software factory artifacts with filesystem persistence and in-memory indexing."""

    def __init__(self, storage_dir: str = "artifacts"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        # run_id -> dict of artifact_id -> Artifact
        self._index: Dict[str, Dict[str, Artifact]] = {}

    def create_artifact(
        self,
        run_id: str,
        node_id: str,
        name: str,
        artifact_type: ArtifactType,
        content: Any,
    ) -> Artifact:
        """Create and persist an artifact for a given run and node."""
        art_id = f"art-{uuid.uuid4().hex[:8]}"

        # Calculate size
        if isinstance(content, (dict, list)):
            content_str = json.dumps(content, indent=2)
        else:
            content_str = str(content)
        size_bytes = len(content_str.encode("utf-8"))

        artifact = Artifact(
            id=art_id,
            run_id=run_id,
            node_id=node_id,
            name=name,
            artifact_type=artifact_type,
            size_bytes=size_bytes,
            content=content,
        )

        # Save to disk
        run_folder = self.storage_dir / run_id
        run_folder.mkdir(parents=True, exist_ok=True)
        file_path = run_folder / f"{art_id}_{name}"
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content_str)

        # Update in-memory index
        if run_id not in self._index:
            self._index[run_id] = {}
        self._index[run_id][art_id] = artifact

        return artifact

    def list_artifacts(self, run_id: str) -> List[ArtifactMetadata]:
        """List metadata for all artifacts belonging to a run."""
        if run_id not in self._index:
            return []
        return [
            ArtifactMetadata(
                id=a.id,
                run_id=a.run_id,
                node_id=a.node_id,
                name=a.name,
                artifact_type=a.artifact_type,
                size_bytes=a.size_bytes,
                created_at=a.created_at,
            )
            for a in self._index[run_id].values()
        ]

    def get_artifact(self, run_id: str, artifact_id: str) -> Optional[Artifact]:
        """Get full artifact content by run_id and artifact_id."""
        return self._index.get(run_id, {}).get(artifact_id)
