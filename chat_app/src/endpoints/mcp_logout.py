import logging

from flask import Response, jsonify, request
from flask.views import MethodView
from requests import RequestException

from runtime_client import RuntimeClient

logger = logging.getLogger(__name__)


class McpLogoutView(MethodView):
    def __init__(self, runtime: RuntimeClient) -> None:
        self._runtime = runtime

    def post(self, name: str) -> tuple[Response, int] | Response:
        if request.headers.get("X-Requested-With") != "chat":
            return jsonify(error="missing X-Requested-With header"), 403

        try:
            logged_out = self._runtime.logout_mcp(name)
        except RequestException as error:
            logger.warning("Could not log out of the MCP server %s: %r", name, error)
            return jsonify(error="agent runtime unavailable"), 503

        if not logged_out:
            return jsonify(error="unknown MCP server"), 404
        return jsonify(requested=True)
