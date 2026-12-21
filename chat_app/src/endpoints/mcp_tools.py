import logging

from flask import Response, jsonify
from flask.views import MethodView
from requests import RequestException

from runtime_client import RuntimeClient

logger = logging.getLogger(__name__)


class McpToolsView(MethodView):
    def __init__(self, runtime: RuntimeClient) -> None:
        self._runtime = runtime

    def get(self, name: str) -> tuple[Response, int] | Response:
        try:
            tools = self._runtime.get_mcp_tools(name)
        except RequestException as error:
            logger.warning("Could not load the tools of the MCP server %s: %r", name, error)
            return jsonify(error="agent runtime unavailable"), 503

        if tools is None:
            return jsonify(error="unknown MCP server"), 404
        return jsonify([tool.model_dump(mode="json") for tool in tools])
