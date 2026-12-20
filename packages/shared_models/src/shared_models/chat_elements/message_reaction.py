from typing import Literal

from .chat_element import ChatElement

Emoji = Literal[
    "thumbs_up",
    "thumbs_down",
    "heart",
    "laugh",
    "surprised",
    "sad",
    "party",
    "fire",
    "eyes",
    "pray",
    "check",
    "thinking",
]


class MessageReaction(ChatElement[Literal["reaction"]]):
    type: Literal["reaction"] = "reaction"
    message_id: str
    emoji: Emoji
