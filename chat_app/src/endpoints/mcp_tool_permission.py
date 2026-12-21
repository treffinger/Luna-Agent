import logging

from flask import Response, jsonify, request
from flask.views import MethodView
from pydantic import ValidationError
from requests import RequestException

from runtime_client import RuntimeClient
from shared_models.mcp import McpToolPermissionChange

logger = logging.getLogger(__name__)


class McpToolPermissionView(MethodView):
    def __init__(self, runtime: RuntimeClient) -> None:
        self._runtime = runtime

    def put(self, name: str, tool: str) -> tuple[Response, int] | Response:
        if request.headers.get("X-Requested-With") != "chat":
            return jsonify(error="missing X-Requested-With header"), 403

        try:
            change = McpToolPermissionChange.model_validate(request.get_json(silent=True))
        except ValidationError:
            return jsonify(error="invalid permission"), 400

        try:
            changed = self._runtime.set_mcp_tool_permission(name, tool, change.permission)
        except RequestException as error:
            logger.warning("Could not change the permission of the MCP tool %s of %s: %r", tool, name, error)
            return jsonify(error="agent runtime unavailable"), 503

        if not changed:
            return jsonify(error="unknown MCP server or tool"), 404
        return jsonify(permission=change.permission)
