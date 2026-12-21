from flask import Response, jsonify, request
from flask.views import MethodView
from pydantic import ValidationError

import broker
from models.mcp import LoginOrigin
from shared_models.mcp_auth import McpLoginRequest

CALLBACK_PATH = "/api/mcp/callback"


class McpLoginView(MethodView):
    def post(self, name: str) -> tuple[Response, int] | Response:
        if request.headers.get("X-Requested-With") != "chat":
            return jsonify(error="missing X-Requested-With header"), 403

        try:
            body = LoginOrigin.model_validate(request.get_json(silent=True))
        except ValidationError:
            return jsonify(error="invalid origin"), 400

        broker.publish_mcp_auth(McpLoginRequest(server=name, redirect_uri=f"{body.origin}{CALLBACK_PATH}"))
        return jsonify(requested=True)
