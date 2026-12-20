from flask import Response, jsonify, request
from flask.views import MethodView
from pydantic import ValidationError

from auth import Authenticator, LoginRequest, UserSession


class LoginView(MethodView):
    def __init__(self, authenticator: Authenticator) -> None:
        self._authenticator = authenticator

    def post(self) -> tuple[Response, int] | Response:
        if request.headers.get("X-Requested-With") != "chat":
            return jsonify(error="missing X-Requested-With header"), 403

        try:
            body = LoginRequest.model_validate(request.get_json(silent=True))
        except ValidationError:
            return jsonify(error="password is required"), 400

        if not self._authenticator.verify(body.password):
            return jsonify(error="wrong password"), 401

        UserSession.start()
        return jsonify(authenticated=True)
