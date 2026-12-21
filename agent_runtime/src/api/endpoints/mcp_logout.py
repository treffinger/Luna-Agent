from flask import Response, jsonify
from flask.views import MethodView

from external_mcp import McpServerRegistry


class McpLogoutView(MethodView):
    def __init__(self, mcp_servers: McpServerRegistry) -> None:
        self._mcp_servers = mcp_servers

    def post(self, name: str) -> tuple[Response, int] | Response:
        if not self._mcp_servers.logout(name):
            return jsonify(error="no MCP server with OAuth login has this name"), 404
        return Response(status=204)
