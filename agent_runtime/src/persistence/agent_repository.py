from pathlib import Path

from logger import logger
from models.definitions import SubagentDefinition

from .agent_store import DEFINITION_FILE, AgentStore


class AgentRepository:
    def __init__(self) -> None:
        self._path = Path("/mnt/agents")

    def get_store(self, agent_id: str) -> AgentStore:
        return AgentStore(self._path / agent_id)

    def load_subagents(self) -> list[SubagentDefinition]:
        definitions = []
        for path in sorted(self._path.glob(f"*/{DEFINITION_FILE}")):
            try:
                definitions.append(AgentStore(path.parent).load_definition())
            except (OSError, ValueError) as e:
                logger.error(f"Could not read {path}. This subagent is not restored.", exc_info=e)
        return definitions
