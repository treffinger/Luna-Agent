from typing import Literal

from pydantic import BaseModel

type ToolPermission = Literal["allowed", "forbidden"]


class McpToolState(BaseModel):
    name: str
    description: str = ""
    permission: ToolPermission
