from shared_models.chat_elements import ChoiceAnswer, Message

from .logged_element import LoggedElement


class LogIndex:
    def __init__(self, user_id: str) -> None:
        self._user_id = user_id
        self.has_user_message = False
        self.offsets: list[int] = []
        self.message_seqs: list[int] = []
        self.message_ids: list[str] = []
        self.seq_by_message_id: dict[str, int] = {}
        self.children: dict[str, list[int]] = {}
        self.answered_message_ids: set[str] = set()

    @property
    def last_seq(self) -> int:
        return len(self.offsets)

    def add(self, offset: int, element: LoggedElement | None) -> int:
        self.offsets.append(offset)
        seq = len(self.offsets)
        if isinstance(element, Message):
            self.message_seqs.append(seq)
            self.message_ids.append(element.id)
            self.seq_by_message_id[element.id] = seq
            if element.sender_id == self._user_id:
                self.has_user_message = True
        elif element is not None:
            self.children.setdefault(element.message_id, []).append(seq)
            if isinstance(element, ChoiceAnswer):
                self.answered_message_ids.add(element.message_id)
        return seq
