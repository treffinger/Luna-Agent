from flask import Response, jsonify, request
from flask.views import MethodView
from pydantic import ValidationError

from external_mcp import McpServerRegistry
from shared_models.mcp import McpToolPermissionChange


class McpToolPermissionView(MethodView):
    def __init__(self, mcp_servers: McpServerRegistry) -> None:
        self._mcp_servers = mcp_servers

    def put(self, name: str, tool: str) -> tuple[Response, int] | Response:
        try:
            change = McpToolPermissionChange.model_validate(request.get_json(silent=True))
        except ValidationError:
            return jsonify(error="invalid body"), 400

        if not self._mcp_servers.set_tool_permission(name, tool, change.permission):
            return jsonify(error="no MCP server with this tool"), 404
        return Response(status=204)
