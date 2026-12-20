from pydantic import BaseModel, ConfigDict, Field

from .memory_entry import MemoryEntry


class MemoryFile(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    file_name: str = Field(min_length=1)
    description: str = Field(min_length=1)
    memories: list[MemoryEntry] = []
