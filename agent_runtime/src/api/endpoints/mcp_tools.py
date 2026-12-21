from flask import Response, jsonify
from flask.views import MethodView

from external_mcp import McpServerRegistry


class McpToolsView(MethodView):
    def __init__(self, mcp_servers: McpServerRegistry) -> None:
        self._mcp_servers = mcp_servers

    def get(self, name: str) -> tuple[Response, int] | Response:
        tools = self._mcp_servers.tools(name)
        if tools is None:
            return jsonify(error="no MCP server has this name"), 404
        return jsonify([tool.model_dump(mode="json") for tool in tools])
