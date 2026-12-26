from flask import Response, jsonify
from flask.views import MethodView
from requests import RequestException

from logger import logger
from observation import SubagentMonitor


class SubagentTerminalView(MethodView):
    def __init__(self, monitor: SubagentMonitor) -> None:
        self._monitor = monitor

    def get(self, agent_id: str) -> tuple[Response, int] | Response:
        try:
            terminal = self._monitor.get_terminal(agent_id)
        except RequestException as e:
            logger.warning(f'Could not load the terminal of agent "{agent_id}": {e}')
            return jsonify(error="terminal workspace unavailable"), 502

        if terminal is None:
            return jsonify(error="no subagent with this ID uses the terminal"), 404
        return jsonify(terminal.model_dump(mode="json"))
