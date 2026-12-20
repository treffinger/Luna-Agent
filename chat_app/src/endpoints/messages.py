from flask import Response, current_app, request
from flask.views import MethodView

import attachments
import broker
from chat_history import ChatLog
from shared_models.chat_elements import Attachment, Message


class MessagesView(MethodView):
    def __init__(self, chat_log: ChatLog) -> None:
        self._chat_log = chat_log

    def post(self) -> Response:
        if request.headers.get("X-Requested-With") != "chat":
            return _error("missing X-Requested-With header", 403)

        content = request.form.get("content", "")
        files = [file for file in request.files.getlist("files") if file.filename]
        if not content.strip() and not files:
            return _error("content must not be empty", 400)

        saved: list[Attachment] = []
        try:
            for file in files:
                saved.append(attachments.save(file))

            message = Message(
                sender_id=broker.INCOMING_QUEUE,
                recipient_id=broker.OUTGOING_QUEUE,
                content=content,
                attachments=saved,
            )
            broker.publish(message)
        except Exception:
            for attachment in saved:
                attachments.delete(attachment)
            raise

        try:
            self._chat_log.append(message)
        except OSError:
            current_app.logger.exception("Could not append message %s to the chat log", message.id)

        return Response(
            message.model_dump_json(include={"id", "timestamp", "attachments"}), mimetype="application/json"
        )


def _error(text: str, status: int) -> Response:
    return Response(f'{{"error": "{text}"}}', status=status, mimetype="application/json")
