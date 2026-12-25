from pydantic import BaseModel

from .history_item import HistoryItem


class HistoryPage(BaseModel):
    items: list[HistoryItem]
    has_more: bool
    last_seq: int
    has_user_message: bool
