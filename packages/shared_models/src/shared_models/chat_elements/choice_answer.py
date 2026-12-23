from typing import Literal

from .chat_element import ChatElement


class ChoiceAnswer(ChatElement[Literal["choice_answer"]]):
    type: Literal["choice_answer"] = "choice_answer"
    message_id: str
    timestamp: str = ""
    selected: list[str]
