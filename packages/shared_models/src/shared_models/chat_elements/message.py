from typing import Literal
from uuid import uuid4

from pydantic import Field

from .attachment import Attachment
from .chat_element import ChatElement
from .choice import Choice


class Message(ChatElement[Literal["message"]]):
    type: Literal["message"] = "message"
    id: str = Field(default_factory=lambda: str(uuid4()))
    timestamp: str = ""
    content: str
    attachments: list[Attachment] = []
    choice: Choice | None = None
