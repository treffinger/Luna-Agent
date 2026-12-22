import sys
import termios
import tty

from rich.console import Console
from rich.prompt import Prompt
from rich.table import Table

from tools import Tool

QUIT_CHOICE = "q"


class Menu:
    def __init__(self, console: Console, tools: list[Tool]) -> None:
        self._console = console
        self._tools = tools

    def run(self) -> None:
        choices = [str(number) for number in range(1, len(self._tools) + 1)] + [QUIT_CHOICE]
        while True:
            self._console.clear()
            self._console.print(self._render())
            choice = Prompt.ask("Select a tool", choices=choices, console=self._console)
            if choice == QUIT_CHOICE:
                return
            self._console.clear()
            self._tools[int(choice) - 1].run(self._console)
            self._wait_for_key()

    def _wait_for_key(self) -> None:
        self._console.print("\n[dim]Press any key to continue...[/dim]", highlight=False)
        if not sys.stdin.isatty():
            sys.stdin.readline()
            return
        descriptor = sys.stdin.fileno()
        previous = termios.tcgetattr(descriptor)
        try:
            tty.setcbreak(descriptor)
            sys.stdin.read(1)
        finally:
            termios.tcsetattr(descriptor, termios.TCSADRAIN, previous)

    def _render(self) -> Table:
        table = Table(title="Luna tools", title_style="bold", show_lines=False)
        table.add_column("#", justify="right", style="cyan")
        table.add_column("Tool", style="bold")
        table.add_column("Description")

        for number, tool in enumerate(self._tools, start=1):
            table.add_row(str(number), tool.name, tool.description)

        table.add_row(str(QUIT_CHOICE), "Quit", "")
        return table
