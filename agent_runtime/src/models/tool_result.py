from typing import Literal

from pydantic import BaseModel


class ToolResult(BaseModel):
    role: Literal["tool"] = "tool"
    content: str | list[dict]
    tool_call_id: str
