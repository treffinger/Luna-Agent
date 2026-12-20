import json
from typing import override

from pydantic import BaseModel, Field

from message_broker import MessageBroker
from shared_models.chat_elements import Message
from workspace_client import WorkspaceClient

from .tool import Tool


class SendFileArgs(BaseModel):
    path: str = Field(description="Absolute path of the file in the terminal workspace")
    message: str = Field(
        default="",
        description="Optional text shown together with the file. This text will appear as a regular message, so you don't need to send a separate one",
    )


class SendFile(Tool[SendFileArgs]):
    def __init__(
        self, message_broker: MessageBroker, sender_id: str, user_id: str, workspace_client: WorkspaceClient
    ) -> None:
        self._message_broker = message_broker
        self._sender_id = sender_id
        self._user_id = user_id
        self._workspace_client = workspace_client
        super().__init__(
            "send_file",
            "Send a file from the terminal workspace to the user in the chat. The user can download it right away.",
            SendFileArgs,
        )

    @override
    def _main(self, args: SendFileArgs) -> str:
        try:
            attachment = self._workspace_client.share_file(args.path)
            self._message_broker.publish_chat_element(
                Message(
                    sender_id=self._sender_id,
                    recipient_id=self._user_id,
                    content=args.message,
                    attachments=[attachment],
                )
            )
        except Exception as e:
            return json.dumps({"error": f"The file could not be sent: {e}"})
        return json.dumps({"status": "File sent."})
