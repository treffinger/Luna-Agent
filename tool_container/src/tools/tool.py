from abc import ABC, abstractmethod

from rich.console import Console


class Tool(ABC):
    @property
    @abstractmethod
    def name(self) -> str: ...

    @property
    @abstractmethod
    def description(self) -> str: ...

    @abstractmethod
    def run(self, console: Console) -> None: ...
