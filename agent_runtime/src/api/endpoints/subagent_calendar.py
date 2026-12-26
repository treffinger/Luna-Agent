from datetime import date

from flask import Response, jsonify, request
from flask.views import MethodView

from schedule import SchedulePlanner


class SubagentCalendarView(MethodView):
    def __init__(self, planner: SchedulePlanner) -> None:
        self._planner = planner

    def get(self) -> tuple[Response, int] | Response:
        try:
            calendar = self._planner.get_calendar(date.fromisoformat(request.args.get("from", "")))
        except (ValueError, OverflowError):
            return jsonify(error="from must be a date"), 400
        return jsonify(calendar.model_dump(mode="json"))
