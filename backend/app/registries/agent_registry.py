"""Agent Registry: CRUD and persistence for AgentDefinitions."""

import json
from pathlib import Path
from typing import Dict, List, Optional
from app.schemas.agent import AgentDefinition


class AgentRegistry:
    def __init__(self, storage_dir: Optional[Path] = None):
        self.storage_dir = storage_dir or Path("catalogs/agents")
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self._agents: Dict[str, AgentDefinition] = {}
        self.reload_from_disk()

    def reload_from_disk(self) -> None:
        """Scan storage_dir for JSON agent files."""
        self._agents.clear()
        if not self.storage_dir.exists():
            return

        for p in self.storage_dir.glob("*.json"):
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
                agent = AgentDefinition.model_validate(data)
                self._agents[agent.id] = agent
            except Exception as e:
                print(f"[AgentRegistry] Warning: failed to parse {p}: {e}")

    def list_agents(self) -> List[AgentDefinition]:
        return list(self._agents.values())

    def get_agent(self, agent_id: str) -> Optional[AgentDefinition]:
        return self._agents.get(agent_id)

    def register_agent(self, agent: AgentDefinition, save_to_disk: bool = True) -> AgentDefinition:
        self._agents[agent.id] = agent
        if save_to_disk:
            self._save_agent_to_disk(agent)
        return agent

    def delete_agent(self, agent_id: str) -> bool:
        if agent_id in self._agents:
            del self._agents[agent_id]
            file_path = self.storage_dir / f"{agent_id}.json"
            if file_path.exists():
                file_path.unlink()
            return True
        return False

    def _save_agent_to_disk(self, agent: AgentDefinition) -> None:
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        file_path = self.storage_dir / f"{agent.id}.json"
        file_path.write_text(agent.model_dump_json(indent=2), encoding="utf-8")
