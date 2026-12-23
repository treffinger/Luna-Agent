from queue import Empty

from flask import Response, request, stream_with_context
from flask.views import MethodView

from chat_history import ChatLog, LoggedElement
from models import IncomingElement
from stream_hub import hub


def _event(seq: int | None, element: IncomingElement | LoggedElement) -> str:
    prefix = "" if seq is None else f"id: {seq}\n"
    return f"{prefix}data: {element.model_dump_json()}\n\n"


class StreamView(MethodView):
    def __init__(self, chat_log: ChatLog) -> None:
        self._chat_log = chat_log

    def get(self) -> Response:
        after = request.args.get("after", type=int)
        queue = hub.subscribe()

        def events():
            try:
                replayed = 0
                if after is not None:
                    items = self._chat_log.read_after(after)
                    replayed = items[-1].seq if items else after
                    for item in items:
                        if item.role != "user":
                            yield _event(item.seq, item.element)

                while True:
                    try:
                        seq, element = queue.get(timeout=15)
                    except Empty:
                        yield ": keepalive\n\n"
                        continue
                    if seq is None or seq > replayed:
                        yield _event(seq, element)
            finally:
                hub.unsubscribe(queue)

        return Response(
            stream_with_context(events()),
            mimetype="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )
