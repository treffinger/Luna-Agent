import json
from typing import override

from pydantic import BaseModel, Field

from communication import PolicyViolationError
from message_broker import MessageBroker
from shared_models.chat_elements import Message

from .tool import Tool


class SendMessageArgs(BaseModel):
    recipient_id: str = Field(description="Recipient ID")
    message: str = Field(description="Message to send")


class SendMessage(Tool[SendMessageArgs]):
    def __init__(self, message_broker: MessageBroker, sender_id: str) -> None:
        self._message_broker = message_broker
        self._sender_id = sender_id
        super().__init__("send_message", "Send a message to a recipient", SendMessageArgs)

    @override
    def _main(self, args: SendMessageArgs) -> str:
        try:
            self._message_broker.publish_chat_element(
                Message(sender_id=self._sender_id, recipient_id=args.recipient_id, content=args.message)
            )
        except PolicyViolationError as e:
            return json.dumps({"error": str(e)})
        return json.dumps({"status": "Message sent."})
