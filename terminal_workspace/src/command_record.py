import os
from pathlib import Path

from shared_models.subagents import CommandStatus, TerminalCommand

MAX_COMMAND_CHARS = 2_000
MAX_TAIL_BYTES = 4_000


class CommandRecord:
    def __init__(self, command: str, stdout: Path, stderr: Path) -> None:
        self._command = command
        self._stdout = stdout
        self._stderr = stderr

    def snapshot(self, status: CommandStatus) -> TerminalCommand:
        command = self._command
        if len(command) > MAX_COMMAND_CHARS:
            command = f"{command[:MAX_COMMAND_CHARS]}\n[...]"

        outputs = [self._read_tail(self._stdout), self._read_tail(self._stderr)]
        return TerminalCommand(command=command, output="\n".join(output for output in outputs if output), status=status)

    def _read_tail(self, path: Path) -> str:
        with path.open("rb") as file:
            size = file.seek(0, os.SEEK_END)
            file.seek(max(0, size - MAX_TAIL_BYTES))
            text = file.read(MAX_TAIL_BYTES).decode(errors="replace").rstrip("\n")
        return f"[...]\n{text}" if size > MAX_TAIL_BYTES else text
