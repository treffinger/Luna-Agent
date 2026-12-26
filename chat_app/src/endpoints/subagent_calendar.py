from datetime import date

from flask import Response, jsonify, request

from .subagent_view import SubagentView


class SubagentCalendarView(SubagentView):
    def get(self) -> tuple[Response, int] | Response:
        try:
            first_day = date.fromisoformat(request.args.get("from", ""))
        except ValueError:
            return jsonify(error="from must be a date"), 400
        return self._respond(lambda: self._runtime.get_subagent_calendar(first_day))
