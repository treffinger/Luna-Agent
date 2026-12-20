from flask import Response, jsonify, request
from flask.views import MethodView
from pydantic import ValidationError

from models.push import PresenceReport
from push import PresenceTracker


class PresenceView(MethodView):
    def __init__(self, presence: PresenceTracker) -> None:
        self._presence = presence

    def post(self) -> tuple[Response, int] | Response:
        if request.headers.get("X-Requested-With") != "chat":
            return jsonify(error="missing X-Requested-With header"), 403
        try:
            report = PresenceReport.model_validate(request.get_json(silent=True))
        except ValidationError:
            return jsonify(error="invalid presence report"), 400
        self._presence.report(report.client_id, report.visible)
        return jsonify(ok=True)
