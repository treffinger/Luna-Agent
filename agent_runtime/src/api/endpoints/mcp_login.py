from flask import Response, jsonify, request
from flask.views import MethodView
from pydantic import ValidationError

from external_mcp import McpServerRegistry
from shared_models.mcp import McpLoginStart


class McpLoginView(MethodView):
    def __init__(self, mcp_servers: McpServerRegistry) -> None:
        self._mcp_servers = mcp_servers

    def post(self, name: str) -> tuple[Response, int]:
        try:
            body = McpLoginStart.model_validate(request.get_json(silent=True))
        except ValidationError:
            return jsonify(error="invalid body"), 400

        if not self._mcp_servers.start_login(name, body.redirect_uri):
            return jsonify(error="no MCP server with OAuth login has this name"), 404
        return jsonify(requested=True), 202
