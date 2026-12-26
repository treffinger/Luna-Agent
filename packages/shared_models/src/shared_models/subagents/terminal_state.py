from pydantic import BaseModel

from .terminal_command import TerminalCommand


class TerminalState(BaseModel):
    working_directory: str | None
    commands: list[TerminalCommand]
