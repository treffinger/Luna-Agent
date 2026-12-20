import base64
import json
from collections.abc import Iterator

from websockets.exceptions import ConnectionClosed
from websockets.sync.client import connect

from logger import logger

URL = "wss://api.openai.com/v1/live/sessions"
MODEL = "gpt-live-1.1"
AUDIO_FORMAT = {"type": "audio/pcma", "rate": 8000}
MAX_CONTENT_CHARS = 1500
START_TIMEOUT_SECONDS = 15


class LiveSession:
    def __init__(self, api_key: str, instructions: str, voice: str) -> None:
        self._socket = connect(
            URL, additional_headers={"Authorization": f"Bearer {api_key}"}, open_timeout=10, max_size=None
        )
        try:
            self._start(instructions, voice)
        except Exception:
            self._socket.close()
            raise

    def events(self) -> Iterator[dict]:
        for message in self._socket:
            yield json.loads(message)

    def send_audio(self, audio: bytes) -> None:
        self._send({"type": "session.input_audio.append", "audio": base64.b64encode(audio).decode()})

    def append_instructions(self, content: str) -> None:
        self._append("session.instructions.append", content, None)

    def append_commentary(self, content: str, delegation_id: str) -> None:
        self._append("session.commentary.append", content, delegation_id)

    def append_thinking(self, content: str, delegation_id: str) -> None:
        self._append("session.thinking.append", content, delegation_id)

    def request_close(self) -> None:
        self._send({"type": "session.close"})

    def close(self) -> None:
        self._socket.close()

    def _start(self, instructions: str, voice: str) -> None:
        self._send(
            {
                "type": "session.start",
                "session": {
                    "model": MODEL,
                    "instructions": instructions,
                    "audio": {"format": AUDIO_FORMAT, "output": {"voice": voice}},
                    "delegation": {"type": "client"},
                    "store": False,
                },
            }
        )
        while True:
            event = json.loads(self._socket.recv(timeout=START_TIMEOUT_SECONDS))
            if event["type"] == "session.started":
                return
            if event["type"] == "error":
                raise RuntimeError(f"The voice session could not be started: {event['error'].get('message')}")

    def _append(self, event_type: str, content: str, delegation_id: str | None) -> None:
        self._send({"type": event_type, "content": content[:MAX_CONTENT_CHARS], "delegation_id": delegation_id})

    def _send(self, event: dict) -> None:
        try:
            self._socket.send(json.dumps(event))
        except ConnectionClosed:
            logger.warning(f'The voice session is closed, "{event["type"]}" was not sent.')
