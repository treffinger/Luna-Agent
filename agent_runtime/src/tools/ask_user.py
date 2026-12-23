import json
from typing import override

from pydantic import BaseModel, Field, ValidationError

from message_broker import MessageBroker
from shared_models.chat_elements import Choice, Message

from .tool import Tool


class AskUserArgs(BaseModel):
    question: str = Field(description="The message with the question, shown above the options")
    options: list[str] = Field(description="The answer options: at least two, each short and unique")
    multiple: bool = Field(description="Whether the user may select several options instead of exactly one")


class AskUser(Tool[AskUserArgs]):
    def __init__(self, message_broker: MessageBroker, sender_id: str, user_id: str) -> None:
        self._message_broker = message_broker
        self._sender_id = sender_id
        self._user_id = user_id
        super().__init__(
            "ask_user",
            "Send the user a message with answer options to tap. The user's selection arrives later as a <choice-answer> for this message.",
            AskUserArgs,
        )

    @override
    def _main(self, args: AskUserArgs) -> str:
        try:
            choice = Choice(multiple=args.multiple, options=args.options)
        except ValidationError as e:
            errors = "; ".join(error["msg"] for error in e.errors())
            return json.dumps({"error": f"Invalid options: {errors}"})

        message = Message(sender_id=self._sender_id, recipient_id=self._user_id, content=args.question, choice=choice)
        self._message_broker.publish_chat_element(message)
        return json.dumps({"status": "Question sent.", "message_id": message.id})
