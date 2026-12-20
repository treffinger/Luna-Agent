from flask import Response, request
from flask.views import MethodView

from chat_history import ChatLog

DEFAULT_LIMIT = 50
MAX_LIMIT = 200


class HistoryView(MethodView):
    def __init__(self, chat_log: ChatLog) -> None:
        self._chat_log = chat_log

    def get(self) -> Response:
        before = request.args.get("before", type=int)
        limit = min(max(request.args.get("limit", default=DEFAULT_LIMIT, type=int), 1), MAX_LIMIT)
        page = self._chat_log.page(before, limit)
        return Response(page.model_dump_json(), mimetype="application/json")
