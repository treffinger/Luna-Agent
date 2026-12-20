from flask import Response, jsonify, request
from flask.views import MethodView
from pydantic import ValidationError

from models.push import EndpointReference, PushSubscription
from push import SubscriptionStore


class PushSubscriptionView(MethodView):
    def __init__(self, store: SubscriptionStore) -> None:
        self._store = store

    def post(self) -> tuple[Response, int] | Response:
        if request.headers.get("X-Requested-With") != "chat":
            return jsonify(error="missing X-Requested-With header"), 403
        try:
            subscription = PushSubscription.model_validate(request.get_json(silent=True))
        except ValidationError:
            return jsonify(error="invalid subscription"), 400
        self._store.upsert(subscription)
        return jsonify(subscribed=True)

    def delete(self) -> tuple[Response, int] | Response:
        if request.headers.get("X-Requested-With") != "chat":
            return jsonify(error="missing X-Requested-With header"), 403
        try:
            reference = EndpointReference.model_validate(request.get_json(silent=True))
        except ValidationError:
            return jsonify(error="endpoint is required"), 400
        self._store.remove(reference.endpoint)
        return jsonify(subscribed=False)
