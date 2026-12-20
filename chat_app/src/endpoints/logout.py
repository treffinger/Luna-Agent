from flask import Response, jsonify, request
from flask.views import MethodView
from pydantic import ValidationError

from auth import UserSession
from models.push import EndpointReference
from push import SubscriptionStore


class LogoutView(MethodView):
    def __init__(self, store: SubscriptionStore | None = None) -> None:
        self._store = store

    def post(self) -> tuple[Response, int] | Response:
        if request.headers.get("X-Requested-With") != "chat":
            return jsonify(error="missing X-Requested-With header"), 403

        if self._store is not None:
            try:
                reference = EndpointReference.model_validate(request.get_json(silent=True))
            except ValidationError:
                pass
            else:
                self._store.remove(reference.endpoint)

        UserSession.end()
        return jsonify(authenticated=False)
