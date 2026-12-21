from flask import Response, jsonify, request
from flask.views import MethodView
from pydantic import ValidationError

from external_mcp import McpServerRegistry
from shared_models.mcp import McpLoginCallback


class McpCallbackView(MethodView):
    def __init__(self, mcp_servers: McpServerRegistry) -> None:
        self._mcp_servers = mcp_servers

    def post(self) -> tuple[Response, int] | Response:
        try:
            callback = McpLoginCallback.model_validate(request.get_json(silent=True))
        except ValidationError:
            return jsonify(error="invalid body"), 400

        if not self._mcp_servers.complete_login(callback):
            return jsonify(error="no running login has this state"), 404
        return Response(status=204)
