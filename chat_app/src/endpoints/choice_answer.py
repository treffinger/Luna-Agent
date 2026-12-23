from threading import Lock

from flask import Response, current_app, jsonify, request
from flask.views import MethodView
from pydantic import ValidationError

import broker
from chat_history import ChatLog
from models import ChoiceSelection
from shared_models.chat_elements import ChoiceAnswer

_answer_lock = Lock()


class ChoiceAnswerView(MethodView):
    def __init__(self, chat_log: ChatLog) -> None:
        self._chat_log = chat_log

    def post(self, message_id: str) -> tuple[Response, int] | Response:
        if request.headers.get("X-Requested-With") != "chat":
            return jsonify(error="missing X-Requested-With header"), 403

        try:
            selection = ChoiceSelection.model_validate(request.get_json(silent=True))
        except ValidationError:
            return jsonify(error="invalid selection"), 400

        with _answer_lock:
            message = self._chat_log.find_message(message_id)
            if message is None or message.choice is None:
                return jsonify(error="unknown question"), 404
            if self._chat_log.is_answered(message_id):
                return jsonify(error="question already answered"), 409
            if not message.choice.accepts(selection.selected):
                return jsonify(error="invalid selection"), 400

            answer = ChoiceAnswer(
                sender_id=broker.INCOMING_QUEUE,
                recipient_id=broker.OUTGOING_QUEUE,
                message_id=message_id,
                selected=selection.selected,
            )
            broker.publish(answer)

            try:
                self._chat_log.append(answer)
            except OSError:
                current_app.logger.exception("Could not append the answer to %s to the chat log", message_id)

        return jsonify(timestamp=answer.timestamp)
