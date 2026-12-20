from typing import Literal

from pydantic import BaseModel

Action = Literal["thinking", "terminal", "browser", "working"]


class OrchestratorStatus(BaseModel):
    type: Literal["status"] = "status"
    action: Action | None
