from uuid import UUID

from flask import Response

from .subagent_view import SubagentView


class SubagentTerminalView(SubagentView):
    def get(self, agent_id: UUID) -> tuple[Response, int] | Response:
        return self._respond(lambda: self._runtime.get_subagent_terminal(agent_id))
