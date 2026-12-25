from pydantic import BaseModel

from .history_entry import HistoryEntry


class AgentContext(BaseModel):
    entries: list[HistoryEntry] = []
    context_tokens: int = 0
