from uuid import UUID

from flask import Response, request

from .subagent_view import SubagentView


class SubagentBrowserView(SubagentView):
    def get(self, agent_id: UUID) -> tuple[Response, int] | Response:
        after = request.args.get("after", type=int)
        return self._respond(lambda: self._runtime.get_subagent_browser(agent_id, after))
