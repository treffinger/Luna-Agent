from dataclasses import replace
from typing import Annotated, Any

from pydantic import BaseModel, TypeAdapter, ValidationError
from rich.console import Console
from rich.markup import escape
from rich.prompt import Confirm, Prompt

from config_wizard.converters import split_commas, split_pairs
from config_wizard.question import Question
from config_wizard.section_form import SectionForm
from shared_models.config import BearerMcpServerConfig, McpServerConfig, NoAuthMcpServerConfig, OAuthMcpServerConfig

NAME = TypeAdapter(Annotated[str, McpServerConfig.model_fields["name"]])

SERVER_MODELS: dict[str, type[BaseModel]] = {
    "none": NoAuthMcpServerConfig,
    "bearer": BearerMcpServerConfig,
    "oauth": OAuthMcpServerConfig,
}

AUTH_QUESTIONS: dict[str, list[Question]] = {
    "none": [],
    "bearer": [Question("token", "What is the bearer token of the server?", secret=True)],
    "oauth": [
        Question(
            "client-id",
            "Which OAuth client ID should be used? (leave empty for dynamic client registration)",
        ),
        Question("client-secret", "Which OAuth client secret should be used? (optional)", secret=True),
        Question(
            "scopes",
            "Which scopes should be requested, separated by commas? (leave empty for the scopes of the server)",
            convert=split_commas,
        ),
        Question(
            "authorization-params",
            "Which additional parameters should the login URL get, as key=value separated by commas? (optional)",
            convert=split_pairs,
        ),
    ],
}


class McpServersSection:
    def __init__(self, console: Console) -> None:
        self._console = console

    def ask(self) -> list[dict[str, Any]]:
        servers: list[dict[str, Any]] = []
        question = "Would you like to add an MCP server whose tools the agents can use?"
        while Confirm.ask(question, default=False, console=self._console):
            taken = {server["name"].lower() for server in servers}
            servers.append(self._ask_server(len(servers) + 1, taken))
            question = "Would you like to add another MCP server?"
        return servers

    def _ask_server(self, number: int, taken: set[str]) -> dict[str, Any]:
        label = escape(f"[MCP server {number}]")
        name = self._ask_name(label, taken)
        auth = Prompt.ask(
            f"{label} Which authentication does the server use?",
            choices=list(SERVER_MODELS),
            default="none",
            console=self._console,
        )
        questions = [Question("url", "What is the URL of the server?"), *AUTH_QUESTIONS[auth]]
        labeled = [replace(question, text=f"{label} {question.text}") for question in questions]
        form = SectionForm(self._console, SERVER_MODELS[auth], labeled, {"name": name, "auth": auth})
        server = form.ask()
        return {"name": server.pop("name"), "url": server.pop("url"), "auth": server.pop("auth"), **server}

    def _ask_name(self, label: str, taken: set[str]) -> str:
        while True:
            name = Prompt.ask(
                f"{label} What should the server be called? (up to 16 letters, digits, - and _)", console=self._console
            )
            try:
                NAME.validate_python(name)
            except ValidationError as error:
                for detail in error.errors(include_input=False, include_url=False):
                    self._console.print(f"[red]name: {detail['msg']}[/red]")
                continue
            if name.lower() in taken:
                self._console.print("[red]Every MCP server needs its own name.[/red]")
                continue
            return name
