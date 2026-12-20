import json
from typing import override

from pydantic import BaseModel, ConfigDict, Field

from memory import MemoryStore, MemoryStoreError

from ..tool import Tool


class CreateMemoryFileArgs(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    memory_file_name: str = Field(min_length=1, description="Name of the new memory file")
    description: str = Field(min_length=1, description="One sentence on what the file contains")


class CreateMemoryFile(Tool[CreateMemoryFileArgs]):
    def __init__(self, memory_store: MemoryStore) -> None:
        self._memory_store = memory_store
        super().__init__("create_memory_file", "Create a new, empty memory file", CreateMemoryFileArgs)

    @override
    def _main(self, args: CreateMemoryFileArgs) -> str:
        try:
            self._memory_store.create_file(args.memory_file_name, args.description)
        except MemoryStoreError as e:
            return json.dumps({"error": str(e)})
        return json.dumps({"status": "Memory file created."})
