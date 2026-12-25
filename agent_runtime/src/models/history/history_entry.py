from pydantic import BaseModel, Field

from ..agent_message import AgentMessage
from ..tool_result import ToolResult
from ..user_message import UserMessage
from .expiry import Expiry

type HistoryMessage = UserMessage | AgentMessage | ToolResult


class HistoryEntry(BaseModel):
    message: HistoryMessage = Field(discriminator="role")
    expiry: Expiry | None = None
