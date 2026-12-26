from typing import Literal

from pydantic import BaseModel

type CommandStatus = Literal["running", "done", "failed"]


class TerminalCommand(BaseModel):
    command: str
    output: str
    status: CommandStatus
