import json
from typing import override

from pydantic import BaseModel, ConfigDict, Field

from memory import MemoryStore, MemoryStoreError

from ..tool import Tool


class DeleteMemoryFileArgs(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    memory_file_name: str = Field(min_length=1, description="Name of the memory file")


class DeleteMemoryFile(Tool[DeleteMemoryFileArgs]):
    def __init__(self, memory_store: MemoryStore) -> None:
        self._memory_store = memory_store
        super().__init__("delete_memory_file", "Delete a memory file with all its memories", DeleteMemoryFileArgs)

    @override
    def _main(self, args: DeleteMemoryFileArgs) -> str:
        try:
            self._memory_store.delete_file(args.memory_file_name)
        except MemoryStoreError as e:
            return json.dumps({"error": str(e)})
        return json.dumps({"status": "Memory file deleted."})
