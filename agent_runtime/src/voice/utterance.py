from dataclasses import dataclass


@dataclass
class Utterance:
    speaker: str
    start_ms: int
    end_ms: int
    text: str
