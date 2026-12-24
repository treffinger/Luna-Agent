from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Callable

if TYPE_CHECKING:
    from models.events import SubagentEvent


class BaseHook(ABC):
    @abstractmethod
    def start(self, emit: Callable[[SubagentEvent], None]) -> None: ...

    @abstractmethod
    def stop(self) -> None: ...
