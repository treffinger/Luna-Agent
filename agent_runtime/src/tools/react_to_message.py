import json
from typing import override

from pydantic import BaseModel, Field

from message_broker import MessageBroker
from shared_models.chat_elements import Emoji, MessageReaction

from .tool import Tool


class ReactToMessageArgs(BaseModel):
    recipient_id: str = Field(description="Recipient ID")
    message_id: str = Field(description="ID of the message you want to react to")
    emoji: Emoji = Field(description="Mmoji to react with")


class ReactToMessage(Tool[ReactToMessageArgs]):
    def __init__(self, message_broker: MessageBroker, sender_id: str, user_id: str) -> None:
        self._message_broker = message_broker
        self._sender_id = sender_id
        self._user_id = user_id
        super().__init__(
            "react_to_message",
            "React to a message from a real person. Agents cannot receive reactions.",
            ReactToMessageArgs,
        )

    @override
    def _main(self, args: ReactToMessageArgs) -> str:
        if args.recipient_id != self._user_id:
            return json.dumps({"error": "Only real people can receive reactions."})

        self._message_broker.publish_chat_element(
            MessageReaction(
                recipient_id=args.recipient_id, sender_id=self._sender_id, message_id=args.message_id, emoji=args.emoji
            )
        )
        return json.dumps({"status": "Reaction sent."})
