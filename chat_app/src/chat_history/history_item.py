from typing import Literal

from pydantic import BaseModel

from .logged_element import LoggedElement

type Role = Literal["user", "assistant"]


class HistoryItem(BaseModel):
    seq: int
    role: Role
    element: LoggedElement
