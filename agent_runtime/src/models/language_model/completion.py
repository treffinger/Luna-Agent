from pydantic import BaseModel

from ..agent_message import AgentMessage


class Completion(BaseModel):
    message: AgentMessage
    context_tokens: int
