import json
from typing import override

from pydantic import BaseModel, ConfigDict, Field

from memory import MemoryStore, MemoryStoreError

from ..tool import Tool


class SetMemoryFileDescriptionArgs(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    memory_file_name: str = Field(min_length=1, description="Name of the memory file")
    new_description: str = Field(min_length=1, description="One sentence on what the file contains")


class SetMemoryFileDescription(Tool[SetMemoryFileDescriptionArgs]):
    def __init__(self, memory_store: MemoryStore) -> None:
        self._memory_store = memory_store
        super().__init__(
            "set_memory_file_description", "Change the description of a memory file", SetMemoryFileDescriptionArgs
        )

    @override
    def _main(self, args: SetMemoryFileDescriptionArgs) -> str:
        try:
            self._memory_store.set_description(args.memory_file_name, args.new_description)
        except MemoryStoreError as e:
            return json.dumps({"error": str(e)})
        return json.dumps({"status": "Description changed."})
