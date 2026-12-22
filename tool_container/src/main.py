from rich.console import Console

from menu import Menu
from tools import HashPasswordTool


def main() -> None:
    console = Console()
    menu = Menu(console, [HashPasswordTool()])
    try:
        menu.run()
    except (KeyboardInterrupt, EOFError):
        console.print()


if __name__ == "__main__":
    main()
