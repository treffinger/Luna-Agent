import logging
from collections.abc import Callable

from flask import Response, jsonify
from flask.views import MethodView
from pydantic import BaseModel
from requests import RequestException

from runtime_client import RuntimeClient

logger = logging.getLogger(__name__)


class SubagentView(MethodView):
    def __init__(self, runtime: RuntimeClient) -> None:
        self._runtime = runtime

    def _respond(self, load: Callable[[], BaseModel | None]) -> tuple[Response, int] | Response:
        try:
            data = load()
        except RequestException as error:
            logger.warning("Could not load subagent data from the agent runtime: %r", error)
            return jsonify(error="agent runtime unavailable"), 503

        if data is None:
            return jsonify(error="not found"), 404
        return Response(data.model_dump_json(), mimetype="application/json", headers={"Cache-Control": "no-store"})
