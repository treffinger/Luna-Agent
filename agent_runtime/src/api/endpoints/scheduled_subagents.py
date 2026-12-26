from flask import Response, jsonify
from flask.views import MethodView

from schedule import SchedulePlanner


class ScheduledSubagentsView(MethodView):
    def __init__(self, planner: SchedulePlanner) -> None:
        self._planner = planner

    def get(self) -> Response:
        return jsonify(self._planner.get_scheduled_subagents().model_dump(mode="json"))
