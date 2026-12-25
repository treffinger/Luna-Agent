import os
import shutil
from pathlib import Path
from threading import Lock

from pydantic import BaseModel

from logger import logger
from models.definitions import SubagentDefinition
from models.history import AgentContext

DEFINITION_FILE = "subagent.json"
CONTEXT_FILE = "context.json"


class AgentStore:
    def __init__(self, path: Path) -> None:
        self._path = path
        self._lock = Lock()
        self._is_deleted = False

    def load_definition(self) -> SubagentDefinition:
        return SubagentDefinition.model_validate_json((self._path / DEFINITION_FILE).read_bytes())

    def save_definition(self, definition: SubagentDefinition) -> None:
        self._write(DEFINITION_FILE, definition)

    def load_context(self) -> AgentContext:
        path = self._path / CONTEXT_FILE
        try:
            return AgentContext.model_validate_json(path.read_bytes())
        except FileNotFoundError:
            return AgentContext()
        except (OSError, ValueError) as e:
            logger.error(f"Could not read {path}. The agent starts with an empty history.", exc_info=e)
            self._set_aside(path)
            return AgentContext()

    def save_context(self, context: AgentContext) -> None:
        self._write(CONTEXT_FILE, context)

    def delete(self) -> None:
        with self._lock:
            self._is_deleted = True
            try:
                (self._path / DEFINITION_FILE).unlink(missing_ok=True)
                if self._path.exists():
                    shutil.rmtree(self._path)
            except OSError as e:
                logger.error(f"Could not delete {self._path}.", exc_info=e)

    def _write(self, file_name: str, content: BaseModel) -> None:
        path = self._path / file_name
        temporary = path.with_suffix(".tmp")
        with self._lock:
            if self._is_deleted:
                return

            try:
                self._path.mkdir(parents=True, exist_ok=True)
                temporary.write_text(content.model_dump_json(), encoding="utf-8")
                os.replace(temporary, path)
            except (OSError, ValueError) as e:
                logger.error(f"Could not save {path}.", exc_info=e)

    def _set_aside(self, path: Path) -> None:
        try:
            os.replace(path, path.with_name(f"{path.name}.invalid"))
        except OSError as e:
            logger.error(f"Could not rename {path}.", exc_info=e)
