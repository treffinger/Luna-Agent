import json
from typing import override

from pydantic import BaseModel, Field

from memory import MemoryStore, MemoryStoreError

from ..tool import Tool


class ReplaceMemoryArgs(BaseModel):
    memory_file_name: str = Field(min_length=1, description="Name of the memory file")
    text: str = Field(
        min_length=1,
        description="Exact passage of a memory, without the '- [last change: ...]' prefix. It must occur exactly once in the file",
    )
    new_text: str = Field(description="Replacement. If nothing is left of the memory, it is removed")


class ReplaceMemory(Tool[ReplaceMemoryArgs]):
    def __init__(self, memory_store: MemoryStore) -> None:
        self._memory_store = memory_store
        super().__init__("replace_memory", "Replace a passage in a memory of a memory file", ReplaceMemoryArgs)

    @override
    def _main(self, args: ReplaceMemoryArgs) -> str:
        try:
            self._memory_store.replace_memory(args.memory_file_name, args.text, args.new_text)
        except MemoryStoreError as e:
            return json.dumps({"error": str(e)})
        return json.dumps({"status": "Memory replaced."})
