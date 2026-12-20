import json
from typing import override

from pydantic import BaseModel, ConfigDict, Field

from context_renderer import ContextRenderer
from memory import MemoryStore, MemoryStoreError

from ..tool import Tool


class LoadMemoryFileArgs(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    memory_file_name: str = Field(min_length=1, description="Name of the memory file")


class LoadMemoryFile(Tool[LoadMemoryFileArgs]):
    def __init__(self, memory_store: MemoryStore) -> None:
        self._memory_store = memory_store
        super().__init__("load_memory_file", "Load all memories of a memory file", LoadMemoryFileArgs)

    @override
    def _main(self, args: LoadMemoryFileArgs) -> str:
        try:
            memory_file = self._memory_store.load_file(args.memory_file_name)
        except MemoryStoreError as e:
            return json.dumps({"error": str(e)})
        return ContextRenderer.render_memory_file(memory_file)
