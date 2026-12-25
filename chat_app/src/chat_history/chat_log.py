import logging
import os
from bisect import bisect_left
from pathlib import Path
from threading import Lock

from pydantic import ValidationError

from shared_models.chat_elements import Message

from .history_item import HistoryItem, Role
from .history_page import HistoryPage
from .log_index import LogIndex
from .logged_element import LOGGED_ELEMENT_ADAPTER, LoggedElement

logger = logging.getLogger(__name__)


class ChatLog:
    def __init__(self, user_id: str) -> None:
        self._path = Path("/history/chat.jsonl")
        self._user_id = user_id
        self._lock = Lock()
        self._index = LogIndex(user_id)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._path.touch()
        self._size = self._load()
        self._fd = os.open(self._path, os.O_WRONLY | os.O_APPEND)

    @property
    def last_seq(self) -> int:
        with self._lock:
            return self._index.last_seq

    def append(self, element: LoggedElement) -> int:
        line = element.model_dump_json().encode() + b"\n"
        with self._lock:
            try:
                if os.write(self._fd, line) != len(line):
                    raise OSError("Short write to the chat log.")
                os.fsync(self._fd)
            except OSError:
                os.ftruncate(self._fd, self._size)
                raise
            seq = self._index.add(self._size, element)
            self._size += len(line)
            return seq

    def page(self, before: int | None, limit: int) -> HistoryPage:
        with self._lock:
            index = self._index
            end = len(index.message_seqs) if before is None else bisect_left(index.message_seqs, before)
            start = max(0, end - limit)
            seqs = list(index.message_seqs[start:end])
            for message_id in index.message_ids[start:end]:
                seqs.extend(index.children.get(message_id, ()))
            seqs.sort()
            offsets = [index.offsets[seq - 1] for seq in seqs]
            last_seq = index.last_seq
            has_user_message = index.has_user_message
        return HistoryPage(
            items=self._read(seqs, offsets),
            has_more=start > 0,
            last_seq=last_seq,
            has_user_message=has_user_message,
        )

    def find_message(self, message_id: str) -> Message | None:
        with self._lock:
            seq = self._index.seq_by_message_id.get(message_id)
            if seq is None:
                return None
            offset = self._index.offsets[seq - 1]
        items = self._read([seq], [offset])
        element = items[0].element if items else None
        return element if isinstance(element, Message) else None

    def is_answered(self, message_id: str) -> bool:
        with self._lock:
            return message_id in self._index.answered_message_ids

    def read_after(self, seq: int) -> list[HistoryItem]:
        with self._lock:
            first = max(seq, 0)
            seqs = list(range(first + 1, self._index.last_seq + 1))
            offsets = self._index.offsets[first:]
        return self._read(seqs, offsets)

    def _load(self) -> int:
        offset = 0
        with self._path.open("rb") as file:
            for raw in file:
                if not raw.endswith(b"\n"):
                    logger.warning("Dropping an incomplete last line of %s", self._path)
                    break
                self._index.add(offset, self._parse(raw))
                offset += len(raw)
        os.truncate(self._path, offset)
        return offset

    def _read(self, seqs: list[int], offsets: list[int]) -> list[HistoryItem]:
        items: list[HistoryItem] = []
        with self._path.open("rb") as file:
            for seq, offset in zip(seqs, offsets):
                file.seek(offset)
                element = self._parse(file.readline())
                if element is not None:
                    items.append(HistoryItem(seq=seq, role=self._role(element), element=element))
        return items

    def _role(self, element: LoggedElement) -> Role:
        return "user" if element.sender_id == self._user_id else "assistant"

    @staticmethod
    def _parse(raw: bytes) -> LoggedElement | None:
        try:
            return LOGGED_ELEMENT_ADAPTER.validate_json(raw)
        except ValidationError:
            logger.warning("Skipping an unreadable line of the chat log")
            return None
