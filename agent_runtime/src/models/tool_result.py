from typing import Literal

from pydantic import BaseModel

from .content_part import ContentPart


class ToolResult(BaseModel):
    role: Literal["tool"] = "tool"
    content: str | list[ContentPart]
    tool_call_id: str
