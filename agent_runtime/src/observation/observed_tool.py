from collections.abc import Callable
from typing import override

from models import ContentPart
from tools import BaseTool


class ObservedTool(BaseTool):
    def __init__(
        self, tool: BaseTool, before_run: Callable[[], None], after_run: Callable[[str], None] | None = None
    ) -> None:
        self.name = tool.name
        self._tool = tool
        self._before_run = before_run
        self._after_run = after_run

    @property
    @override
    def schema(self) -> dict:
        return self._tool.schema

    @override
    def run(self, raw_args: str) -> str | list[ContentPart]:
        self._before_run()
        result = self._tool.run(raw_args)
        if self._after_run:
            self._after_run(self.name)
        return result

    @override
    def close(self) -> None:
        self._tool.close()
