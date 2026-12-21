import logging

from flask import Response, render_template, request
from flask.views import MethodView
from requests import RequestException

from runtime_client import RuntimeClient
from shared_models.mcp import McpLoginCallback

logger = logging.getLogger(__name__)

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
    def __init__(self, language: str, runtime: RuntimeClient) -> None:
        self._language = language
        self._runtime = runtime

    def get(self) -> Response:
        state = request.args.get("state")
        code = request.args.get("code")
        error = request.args.get("error")
        delivered = False
        if state:
            delivered = self._deliver(
                McpLoginCallback(state=state, code=code, iss=request.args.get("iss"), error=error)
            )
        succeeded = delivered and bool(code) and not error

        text = TEXTS[self._language]["received" if succeeded else "failed"]
        return Response(
            render_template("mcp_callback.html", language=self._language, text=text),
            status=200 if succeeded else 400,
            mimetype="text/html",
            headers={"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"},
        )

    def _deliver(self, callback: McpLoginCallback) -> bool:
        try:
            return self._runtime.complete_mcp_login(callback)
        except RequestException as error:
            logger.warning("Could not hand over an MCP login callback: %r", error)
            return False
