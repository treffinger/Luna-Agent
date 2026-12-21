from flask import Response, jsonify, request
from flask.views import MethodView

import broker
from shared_models.mcp_auth import McpLogoutRequest


class McpLogoutView(MethodView):
    def post(self, name: str) -> tuple[Response, int] | Response:
        if request.headers.get("X-Requested-With") != "chat":
            return jsonify(error="missing X-Requested-With header"), 403

        broker.publish_mcp_auth(McpLogoutRequest(server=name))
        return jsonify(requested=True)
