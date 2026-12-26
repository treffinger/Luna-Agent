from flask import Response

from .subagent_view import SubagentView


class ScheduledSubagentsView(SubagentView):
    def get(self) -> tuple[Response, int] | Response:
        return self._respond(self._runtime.get_scheduled_subagents)
