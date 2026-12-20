from pydantic import BaseModel, ConfigDict, Field


class MemoryEntry(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    last_change: str
    content: str = Field(min_length=1)
