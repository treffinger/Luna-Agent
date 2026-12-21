from flask import Response, render_template, request
from flask.views import MethodView

import broker
from shared_models.mcp_auth import McpLoginCallback

TEXTS = {
    "de": {
        "received": "Du kannst dieses Fenster jetzt schließen und zu Luna zurückkehren.",
        "failed": "Die Anmeldung ist fehlgeschlagen. Schließe dieses Fenster und versuche es in Luna erneut.",
    },
    "en": {
        "received": "You can close this window now and return to Luna.",
        "failed": "The sign-in failed. Close this window and try again in Luna.",
    },
}


class McpCallbackView(MethodView):
    def __init__(self, language: str) -> None:
        self._language = language

    def get(self) -> Response:
        state = request.args.get("state")
        code = request.args.get("code")
        error = request.args.get("error")
        succeeded = bool(state and code and not error)

        if state:
            broker.publish_mcp_auth(McpLoginCallback(state=state, code=code, iss=request.args.get("iss"), error=error))

        text = TEXTS[self._language]["received" if succeeded else "failed"]
        return Response(
            render_template("mcp_callback.html", language=self._language, text=text),
            status=200 if state else 400,
            mimetype="text/html",
            headers={"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"},
        )
