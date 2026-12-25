from typing import Literal

from litellm.types.utils import ChatCompletionMessageCustomToolCall, ChatCompletionMessageToolCall
from pydantic import BaseModel


class AgentMessage(BaseModel):
    role: Literal["assistant"] = "assistant"
    content: str | None
    tool_calls: list[ChatCompletionMessageToolCall | ChatCompletionMessageCustomToolCall]
    reasoning_content: str | None = None
