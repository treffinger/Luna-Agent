from typing import Any, Literal

from pydantic import BaseModel


class AgentMessage(BaseModel):
    role: Literal["assistant"] = "assistant"
    content: str | None
    tool_calls: list[Any]
    reasoning_content: str | None = None
