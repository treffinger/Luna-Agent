import json
from collections.abc import Iterator
from threading import Event, Lock

from websockets.sync.client import connect
from websockets.typing import Subprotocol

ALAW_SILENCE = b"\xd5"
DEFAULT_FRAME_SIZE = 160
MAX_MESSAGE_SIZE = 64000


class MediaSocket:
    def __init__(self, url: str) -> None:
        self._socket = connect(url, subprotocols=[Subprotocol("media")], open_timeout=10, max_size=None)
        self._frame_size = DEFAULT_FRAME_SIZE
        self._pending = bytearray()
        self._lock = Lock()
        self._drained = Event()

    def receive(self) -> Iterator[bytes]:
        for message in self._socket:
            if isinstance(message, bytes):
                yield message
            else:
                self._handle_event(json.loads(message))

    def play(self, audio: bytes) -> None:
        with self._lock:
            self._pending.extend(audio)
            self._send_frames()

    def wait_until_played(self, timeout: float) -> bool:
        with self._lock:
            remainder = len(self._pending) % self._frame_size
            if remainder:
                self._pending.extend(ALAW_SILENCE * (self._frame_size - remainder))
                self._send_frames()
            self._drained.clear()
            self._socket.send(json.dumps({"command": "REPORT_QUEUE_DRAINED"}))
        return self._drained.wait(timeout)

    def close(self) -> None:
        self._socket.close()

    def _send_frames(self) -> None:
        while len(self._pending) >= self._frame_size:
            size = min(len(self._pending), MAX_MESSAGE_SIZE) // self._frame_size * self._frame_size
            self._socket.send(bytes(self._pending[:size]))
            del self._pending[:size]

    def _handle_event(self, event: dict) -> None:
        if event.get("event") == "MEDIA_START":
            self._frame_size = int(event["optimal_frame_size"])
        elif event.get("event") == "QUEUE_DRAINED":
            self._drained.set()
