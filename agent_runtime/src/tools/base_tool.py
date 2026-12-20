from abc import ABC, abstractmethod


class BaseTool(ABC):
    name: str

    @property
    @abstractmethod
    def schema(self) -> dict: ...

    @abstractmethod
    def run(self, raw_args: str) -> str | list[dict]: ...
