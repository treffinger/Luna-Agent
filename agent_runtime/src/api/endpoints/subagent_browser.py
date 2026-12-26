from flask import Response, jsonify, request
from flask.views import MethodView
from requests import RequestException

from logger import logger
from observation import SubagentMonitor


class SubagentBrowserView(MethodView):
    def __init__(self, monitor: SubagentMonitor) -> None:
        self._monitor = monitor

    def get(self, agent_id: str) -> tuple[Response, int] | Response:
        try:
            frame = self._monitor.get_browser_frame(agent_id, request.args.get("after", type=int))
        except RequestException as e:
            logger.warning(f'Could not load the browser view of agent "{agent_id}": {e}')
            return jsonify(error="browser unavailable"), 502

        if frame is None:
            return jsonify(error="no subagent with this ID has an open page"), 404
        return jsonify(frame.model_dump(mode="json"))
