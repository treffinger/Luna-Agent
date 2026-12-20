from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Callable

if TYPE_CHECKING:
    from models import TriggerEvent


class BaseHook(ABC):
    @abstractmethod
    def start(self, emit: Callable[[TriggerEvent], None]) -> None: ...

    @abstractmethod
    def stop(self) -> None: ...
