from abc import ABC, abstractmethod
from typing import Any

from rich.console import Console


class ConfigSection(ABC):
    @property
    @abstractmethod
    def key(self) -> str: ...

    @property
    @abstractmethod
    def title(self) -> str: ...

    @abstractmethod
    def ask(self, console: Console, config: dict[str, Any]) -> Any | None: ...
