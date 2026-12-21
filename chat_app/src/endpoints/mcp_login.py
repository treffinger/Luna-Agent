import logging

from flask import Response, jsonify, request
from flask.views import MethodView
from pydantic import ValidationError
from requests import RequestException

from models.mcp import LoginOrigin
from runtime_client import RuntimeClient

CALLBACK_PATH = "/api/mcp/callback"

logger = logging.getLogger(__name__)


class McpLoginView(MethodView):
    def __init__(self, runtime: RuntimeClient) -> None:
        self._runtime = runtime

    def post(self, name: str) -> tuple[Response, int] | Response:
        if request.headers.get("X-Requested-With") != "chat":
            return jsonify(error="missing X-Requested-With header"), 403

        try:
            body = LoginOrigin.model_validate(request.get_json(silent=True))
        except ValidationError:
            return jsonify(error="invalid origin"), 400

        try:
            started = self._runtime.start_mcp_login(name, f"{body.origin}{CALLBACK_PATH}")
        except RequestException as error:
            logger.warning("Could not start the login to the MCP server %s: %r", name, error)
            return jsonify(error="agent runtime unavailable"), 503

        if not started:
            return jsonify(error="unknown MCP server"), 404
        return jsonify(requested=True)
