import logging

from flask import Response, jsonify
from flask.views import MethodView
from packaging.version import InvalidVersion
from pydantic import ValidationError
from requests import RequestException

from update_checker import UpdateChecker

logger = logging.getLogger(__name__)


class UpdateView(MethodView):
    def __init__(self, checker: UpdateChecker) -> None:
        self._checker = checker

    def get(self) -> tuple[Response, int] | Response:
        try:
            status = self._checker.check()
        except (RequestException, ValidationError, InvalidVersion) as error:
            logger.warning("Could not check for updates: %r", error)
            return jsonify(error="update check failed"), 503
        return jsonify(status.model_dump(mode="json"))
