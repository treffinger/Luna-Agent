from typing import override

from rich.console import Console
from rich.prompt import Prompt
from werkzeug.security import generate_password_hash

from tools.tool import Tool


class HashPasswordTool(Tool):
    @property
    @override
    def name(self) -> str:
        return "Generate password hash"

    @property
    @override
    def description(self) -> str:
        return "Creates the scrypt hash for app.password-hash in config.yml"

    @override
    def run(self, console: Console) -> None:
        password = Prompt.ask("Password", password=True, console=console)
        if not password:
            console.print("[red]The password must not be empty.[/red]")
            return
        if password != Prompt.ask("Repeat password", password=True, console=console):
            console.print("[red]The passwords do not match.[/red]")
            return

        password_hash = generate_password_hash(password, method="scrypt")
        console.print("\nSet this line under [bold]app[/bold] in config.yml:\n")
        console.print(f'password-hash: "{password_hash}"', highlight=False, soft_wrap=True)
