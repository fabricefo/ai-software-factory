"""Skill Registry: manages SKILL.md compliant skills with file and memory storage."""

from pathlib import Path
from typing import Dict, List, Optional
from app.schemas.skill import SkillDefinition


class SkillRegistry:
    def __init__(self, storage_dir: Optional[Path] = None):
        self.storage_dir = storage_dir or Path("catalogs/skills")
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self._skills: Dict[str, SkillDefinition] = {}
        self.reload_from_disk()

    def reload_from_disk(self) -> None:
        """Scan storage_dir for SKILL.md / skill files and load them."""
        self._skills.clear()
        if not self.storage_dir.exists():
            return

        # Prioritize SKILL.md files or top-level *.md files
        skill_files = list(self.storage_dir.glob("**/SKILL.md"))
        if not skill_files:
            skill_files = [
                p for p in self.storage_dir.glob("**/*.md")
                if p.name.upper() != "README.MD" and p.parent.name not in ("references", "templates", "scripts", "assets")
            ]

        for p in skill_files:
            try:
                content = p.read_text(encoding="utf-8")
                skill = SkillDefinition.from_skill_md(content)
                if skill.name and skill.name != "unnamed-skill":
                    self._skills[skill.name] = skill
            except Exception as e:
                print(f"[SkillRegistry] Warning: failed to parse {p}: {e}")

    def list_skills(self) -> List[SkillDefinition]:
        return list(self._skills.values())

    def get_skill(self, name: str) -> Optional[SkillDefinition]:
        return self._skills.get(name)

    def register_skill(self, skill: SkillDefinition, save_to_disk: bool = True) -> SkillDefinition:
        self._skills[skill.name] = skill
        if save_to_disk:
            self._save_skill_to_disk(skill)
        return skill

    def delete_skill(self, name: str) -> bool:
        if name in self._skills:
            del self._skills[name]
            dir_path = self.storage_dir / name
            if (dir_path / "SKILL.md").exists():
                (dir_path / "SKILL.md").unlink()
                try:
                    dir_path.rmdir()
                except OSError:
                    pass
            file_path = self.storage_dir / f"{name}.md"
            if file_path.exists():
                file_path.unlink()
            return True
        return False

    def _save_skill_to_disk(self, skill: SkillDefinition) -> None:
        skill_dir = self.storage_dir / skill.name
        skill_dir.mkdir(parents=True, exist_ok=True)
        file_path = skill_dir / "SKILL.md"
        file_path.write_text(skill.to_skill_md(), encoding="utf-8")
