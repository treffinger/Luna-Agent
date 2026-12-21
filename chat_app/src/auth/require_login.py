from flask import Response, jsonify, request

from .user_session import UserSession

PUBLIC_ENDPOINTS = frozenset({"static", "index", "session", "login", "service_worker", "mcp_callback"})


def require_login() -> tuple[Response, int] | None:
    if request.endpoint is None or request.endpoint in PUBLIC_ENDPOINTS or UserSession.is_authenticated():
        return None
    return jsonify(error="authentication required"), 401
