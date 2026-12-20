from typing import Literal

from .chat_element import ChatElement


class ReadReceipt(ChatElement[Literal["read"]]):
    type: Literal["read"] = "read"
    message_id: str
