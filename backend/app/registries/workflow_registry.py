"""Workflow Registry: CRUD, import/export (JSON & YAML) and storage for WorkflowDefinitions."""

import json
from pathlib import Path
from typing import Dict, List, Optional
import yaml
from app.schemas.workflow import WorkflowDefinition


class WorkflowRegistry:
    def __init__(self, storage_dir: Optional[Path] = None):
        self.storage_dir = storage_dir or Path("catalogs/workflows")
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self._workflows: Dict[str, WorkflowDefinition] = {}
        self.reload_from_disk()

    def reload_from_disk(self) -> None:
        """Scan storage_dir for JSON and YAML workflow definitions."""
        self._workflows.clear()
        if not self.storage_dir.exists():
            return

        for p in self.storage_dir.glob("*.*"):
            if p.suffix in (".json", ".yaml", ".yml"):
                try:
                    text = p.read_text(encoding="utf-8")
                    if p.suffix == ".json":
                        data = json.loads(text)
                    else:
                        data = yaml.safe_load(text)
                    wf = WorkflowDefinition.model_validate(data)
                    self._workflows[wf.id] = wf
                except Exception as e:
                    print(f"[WorkflowRegistry] Warning: failed to parse {p}: {e}")

    def list_workflows(self) -> List[WorkflowDefinition]:
        return list(self._workflows.values())

    def get_workflow(self, workflow_id: str) -> Optional[WorkflowDefinition]:
        return self._workflows.get(workflow_id)

    def register_workflow(self, wf: WorkflowDefinition, save_to_disk: bool = True) -> WorkflowDefinition:
        self._workflows[wf.id] = wf
        if save_to_disk:
            self._save_to_disk(wf)
        return wf

    def delete_workflow(self, workflow_id: str) -> bool:
        if workflow_id in self._workflows:
            del self._workflows[workflow_id]
            for ext in (".json", ".yaml", ".yml"):
                f = self.storage_dir / f"{workflow_id}{ext}"
                if f.exists():
                    f.unlink()
            return True
        return False

    def export_as_yaml(self, workflow_id: str) -> Optional[str]:
        wf = self.get_workflow(workflow_id)
        if not wf:
            return None
        return yaml.dump(wf.model_dump(mode="json"), sort_keys=False, allow_unicode=True)

    def import_from_yaml(self, yaml_content: str, save_to_disk: bool = True) -> WorkflowDefinition:
        data = yaml.safe_load(yaml_content)
        wf = WorkflowDefinition.model_validate(data)
        return self.register_workflow(wf, save_to_disk=save_to_disk)

    def export_as_json(self, workflow_id: str) -> Optional[str]:
        wf = self.get_workflow(workflow_id)
        if not wf:
            return None
        return wf.model_dump_json(indent=2)

    def import_from_json(self, json_content: str, save_to_disk: bool = True) -> WorkflowDefinition:
        data = json.loads(json_content)
        wf = WorkflowDefinition.model_validate(data)
        return self.register_workflow(wf, save_to_disk=save_to_disk)

    def _save_to_disk(self, wf: WorkflowDefinition) -> None:
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        file_path = self.storage_dir / f"{wf.id}.json"
        file_path.write_text(wf.model_dump_json(indent=2), encoding="utf-8")
