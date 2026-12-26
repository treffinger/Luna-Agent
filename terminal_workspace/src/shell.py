import asyncio
import os
import signal
import tempfile
from collections import deque
from pathlib import Path

from command_record import CommandRecord
from exceptions import ShellError
from models import CommandError, CommandResult
from shared_models.subagents import CommandStatus, TerminalCommand, TerminalState

MAX_OUTPUT_BYTES = 100_000
MAX_FINISHED_COMMANDS = 20
INTERRUPT_GRACE_SECONDS = 2


class Shell:
    def __init__(self) -> None:
        self._process: asyncio.subprocess.Process | None = None
        self._lock = asyncio.Lock()
        self._running: CommandRecord | None = None
        self._finished: deque[TerminalCommand] = deque(maxlen=MAX_FINISHED_COMMANDS)

    async def run(self, command: str, timeout: float) -> CommandResult | CommandError:
        async with self._lock:
            with tempfile.TemporaryDirectory() as tmp:
                script, stdout, stderr = Path(tmp, "cmd"), Path(tmp, "out"), Path(tmp, "err")
                script.write_text(command + "\n")
                stdout.touch()
                stderr.touch()

                self._running = CommandRecord(command, stdout, stderr)
                status: CommandStatus = "failed"
                try:
                    await self._execute(f". {script} >{stdout} 2>{stderr} </dev/null", timeout)
                    status = "done"
                except ShellError as e:
                    return CommandError(error=str(e), stdout=_read(stdout), stderr=_read(stderr))
                except BaseException:
                    self._kill()
                    raise
                finally:
                    self._finished.append(self._running.snapshot(status))
                    self._running = None

                return CommandResult(stdout=_read(stdout), stderr=_read(stderr))

    def state(self) -> TerminalState:
        commands = list(self._finished)
        if self._running:
            commands.append(self._running.snapshot("running"))
        return TerminalState(working_directory=self._working_directory(), commands=commands)

    def close(self) -> None:
        self._kill()

    def _working_directory(self) -> str | None:
        if self._process is None:
            return None
        try:
            return os.readlink(f"/proc/{self._process.pid}/cwd")
        except OSError:
            return None

    async def _execute(self, line: str, timeout: float) -> None:
        process = await self._get_process()
        assert process.stdin is not None and process.stdout is not None
        children_before = _children(process.pid)

        process.stdin.write(f"{line}; echo done\n".encode())
        await process.stdin.drain()
        done = asyncio.ensure_future(process.stdout.readline())

        error = None
        if not (await asyncio.wait({done}, timeout=timeout))[0]:
            error = f"Timeout: command exceeded the maximum runtime of {timeout}s."
            process.send_signal(signal.SIGUSR1)
            for pid in _children(process.pid) - children_before:
                _kill_tree(pid)
            if not (await asyncio.wait({done}, timeout=INTERRUPT_GRACE_SECONDS))[0]:
                done.cancel()
                self._kill()
                raise ShellError(f"{error} The shell was restarted, its environment is reset.")

        if not done.result():
            self._kill()
            reason = error or "The command terminated the shell."
            raise ShellError(f"{reason} The shell was restarted, its environment is reset.")

        if error:
            raise ShellError(error)

    async def _get_process(self) -> asyncio.subprocess.Process:
        if self._process is None or self._process.returncode is not None:
            self._process = await asyncio.create_subprocess_exec(
                "bash",
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.DEVNULL,
                start_new_session=True,
            )
            assert self._process.stdin is not None
            self._process.stdin.write(b"trap 'return 124' USR1\n")

        return self._process

    def _kill(self) -> None:
        if self._process is not None:
            try:
                os.killpg(self._process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            self._process = None


def _children(pid: int) -> set[int]:
    try:
        return {int(child) for child in Path(f"/proc/{pid}/task/{pid}/children").read_text().split()}
    except FileNotFoundError:
        return set()


def _kill_tree(pid: int) -> None:
    children = _children(pid)
    try:
        os.kill(pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    for child in children:
        _kill_tree(child)


def _read(path: Path) -> str:
    with path.open("rb") as file:
        data = file.read(MAX_OUTPUT_BYTES + 1)

    text = data[:MAX_OUTPUT_BYTES].decode(errors="replace")
    if len(data) > MAX_OUTPUT_BYTES:
        text += "\n[output truncated]"

    return text
