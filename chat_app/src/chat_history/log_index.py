from shared_models.chat_elements import Message

from .logged_element import LoggedElement


class LogIndex:
    def __init__(self) -> None:
        self.offsets: list[int] = []
        self.message_seqs: list[int] = []
        self.message_ids: list[str] = []
        self.children: dict[str, list[int]] = {}

    @property
    def last_seq(self) -> int:
        return len(self.offsets)

    def add(self, offset: int, element: LoggedElement | None) -> int:
        self.offsets.append(offset)
        seq = len(self.offsets)
        if isinstance(element, Message):
            self.message_seqs.append(seq)
            self.message_ids.append(element.id)
        elif element is not None:
            self.children.setdefault(element.message_id, []).append(seq)
        return seq
