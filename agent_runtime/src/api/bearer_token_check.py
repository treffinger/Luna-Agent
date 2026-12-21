import hmac

from flask import Response, jsonify, request


class BearerTokenCheck:
    def __init__(self, token: str) -> None:
        self._expected = f"Bearer {token}".encode()

    def __call__(self) -> tuple[Response, int] | None:
        received = request.headers.get("Authorization", "").encode()
        if hmac.compare_digest(received, self._expected):
            return None
        return jsonify(error="authentication required"), 401
