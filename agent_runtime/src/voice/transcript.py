import time
from threading import Lock

from voice.utterance import Utterance

AGENT = "Luna"
CALLEE = "Callee"
PAUSE_MS = 1200


class Transcript:
    def __init__(self) -> None:
        self._utterances: list[Utterance] = []
        self._latest: dict[str, Utterance] = {}
        self._received_at: dict[str, float] = {}
        self._lock = Lock()

    @property
    def is_empty(self) -> bool:
        return not self._utterances

    def add(self, speaker: str, text: str, start_ms: int, end_ms: int) -> None:
        with self._lock:
            self._received_at[speaker] = time.monotonic()
            utterance = self._latest.get(speaker)
            if utterance and start_ms - utterance.end_ms <= PAUSE_MS:
                utterance.text += text
                utterance.end_ms = end_ms
                return

            utterance = Utterance(speaker, start_ms, end_ms, text)
            self._latest[speaker] = utterance
            self._utterances.append(utterance)

    def seconds_since(self, speaker: str) -> float:
        received_at = self._received_at.get(speaker)
        return float("inf") if received_at is None else time.monotonic() - received_at

    def render(self) -> str:
        with self._lock:
            utterances = sorted(self._utterances, key=lambda utterance: utterance.start_ms)
            return "\n".join(f"{utterance.speaker}: {utterance.text.strip()}" for utterance in utterances)
