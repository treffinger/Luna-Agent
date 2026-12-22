from typing import override

from rich.console import Console

from password_prompt import PasswordPrompt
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
        password_hash = PasswordPrompt(console).ask_hash()
        if password_hash is None:
            return

        console.print("\nSet this line under [bold]app[/bold] in config.yml:\n")
        console.print(f'password-hash: "{password_hash}"', highlight=False, soft_wrap=True)
