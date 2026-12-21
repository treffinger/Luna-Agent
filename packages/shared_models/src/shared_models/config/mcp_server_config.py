from pydantic import BaseModel, ConfigDict, Field

from .config_types import HttpUrlString


class McpServerConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    name: str = Field(pattern=r"^[A-Za-z0-9_-]+$", max_length=64)
    url: HttpUrlString
