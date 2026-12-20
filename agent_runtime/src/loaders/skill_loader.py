from pathlib import Path

import yaml

from logger import logger
from models import Skill

BUILTIN_SKILLS_PATH = Path("/mnt/builtin-skills")
USER_SKILLS_PATH = Path("/mnt/skills")


class SkillLoader:
    def load(self) -> list[Skill]:
        skills: dict[str, Skill] = {}
        for directory in (BUILTIN_SKILLS_PATH, USER_SKILLS_PATH):
            for path in sorted(directory.glob("*/SKILL.md")):
                try:
                    skill = self._load_skill(path)
                except (OSError, ValueError, yaml.YAMLError) as error:
                    logger.warning(f"Skipping skill {path}: {error}")
                else:
                    skills[skill.name] = skill
        return list(skills.values())

    def _load_skill(self, path: Path) -> Skill:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
        if not lines or lines[0].rstrip() != "---":
            raise ValueError("missing frontmatter")

        end = next((i for i, line in enumerate(lines[1:], 1) if line.rstrip() == "---"), None)
        if end is None:
            raise ValueError("unterminated frontmatter")

        frontmatter = yaml.safe_load("\n".join(lines[1:end]))
        if not isinstance(frontmatter, dict):
            raise ValueError("frontmatter is not a mapping")

        return Skill.model_validate({**frontmatter, "location": str(path)})
