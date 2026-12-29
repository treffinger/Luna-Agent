from typing import Literal

from pydantic import BaseModel

from .action import Action


class OrchestratorStatus(BaseModel):
    type: Literal["status"] = "status"
    action: Action | None
