from queue import Queue
from threading import Lock

from models import IncomingElement
from shared_models.agent_activity import CallActivity, OrchestratorStatus, SubagentActivity
from shared_models.mcp_auth import McpServerStates

type HubEntry = tuple[int | None, IncomingElement]


class StreamHub:
    def __init__(self) -> None:
        self._subscribers: set[Queue[HubEntry]] = set()
        self._latest_states: dict[type, IncomingElement] = {}
        self._lock = Lock()

    def subscribe(self) -> Queue[HubEntry]:
        queue: Queue[HubEntry] = Queue()
        with self._lock:
            for state in self._latest_states.values():
                queue.put((None, state))
            self._subscribers.add(queue)
        return queue

    def unsubscribe(self, queue: Queue[HubEntry]) -> None:
        with self._lock:
            self._subscribers.discard(queue)

    def publish(self, message: IncomingElement, seq: int | None = None) -> None:
        with self._lock:
            if isinstance(message, (SubagentActivity, OrchestratorStatus, CallActivity, McpServerStates)):
                self._latest_states[type(message)] = message
            for queue in self._subscribers:
                queue.put((seq, message))


hub = StreamHub()
