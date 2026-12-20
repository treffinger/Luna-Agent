from flask import Response, current_app, jsonify
from flask.views import MethodView

from auth import UserSession


class SessionView(MethodView):
    def __init__(self, language: str, push_public_key: str | None = None) -> None:
        self._language = language
        self._push_public_key = push_public_key

    def get(self) -> Response:
        authenticated = UserSession.is_authenticated()
        return jsonify(
            authenticated=authenticated,
            language=self._language,
            max_upload_bytes=current_app.config["MAX_CONTENT_LENGTH"],
            push_public_key=self._push_public_key if authenticated else None,
        )
