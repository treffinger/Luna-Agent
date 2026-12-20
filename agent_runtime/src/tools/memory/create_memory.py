import json
from typing import override

from pydantic import BaseModel, ConfigDict, Field

from memory import MemoryStore, MemoryStoreError

from ..tool import Tool


class CreateMemoryArgs(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    memory_file_name: str = Field(min_length=1, description="Name of an existing memory file")
    text: str = Field(min_length=1, description="The new memory")


class CreateMemory(Tool[CreateMemoryArgs]):
    def __init__(self, memory_store: MemoryStore) -> None:
        self._memory_store = memory_store
        super().__init__("create_memory", "Add a new memory to a memory file", CreateMemoryArgs)

    @override
    def _main(self, args: CreateMemoryArgs) -> str:
        try:
            self._memory_store.create_memory(args.memory_file_name, args.text)
        except MemoryStoreError as e:
            return json.dumps({"error": str(e)})
        return json.dumps({"status": "Memory created."})
