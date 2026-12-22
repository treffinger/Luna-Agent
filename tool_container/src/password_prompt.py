from rich.console import Console
from rich.prompt import Prompt
from werkzeug.security import generate_password_hash


class PasswordPrompt:
    def __init__(self, console: Console) -> None:
        self._console = console

    def ask_hash(self) -> str | None:
        password = Prompt.ask("Please enter the password (input is hidden)", password=True, console=self._console)
        if not password:
            self._console.print("[red]The password must not be empty.[/red]")
            return None
        if password != Prompt.ask("Please repeat the password (input is hidden)", password=True, console=self._console):
            self._console.print("[red]The passwords do not match.[/red]")
            return None
        return generate_password_hash(password, method="scrypt")
