from typing import Any, override

from rich.console import Console

from config_wizard.config_section import ConfigSection
from config_wizard.question import Question
from config_wizard.random_secret import random_secret
from config_wizard.section_form import SectionForm
from password_prompt import PasswordPrompt
from shared_models.config import AppConfig


class AppSection(ConfigSection):
    @property
    @override
    def key(self) -> str:
        return "app"

    @property
    @override
    def title(self) -> str:
        return "Web interface"

    @override
    def ask(self, console: Console, config: dict[str, Any]) -> dict[str, Any]:
        console.print("Please choose the password you want to use to sign in to the web interface.")
        password_hash = PasswordPrompt(console).ask_hash()
        while password_hash is None:
            password_hash = PasswordPrompt(console).ask_hash()

        questions = [
            Question(
                "language",
                "Which language should the web interface use?",
                default="en",
                choices=("de", "en"),
            ),
            Question(
                "push-contact",
                "Which contact should the push services get? A mailto: address or https:// URL "
                "(leave empty to turn push notifications off)",
            ),
        ]
        fixed = {"password-hash": password_hash, "runtime-api-token": random_secret(64)}
        console.print("[dim]A random runtime-api-token has been generated for you.[/dim]")
        return SectionForm(console, AppConfig, questions, fixed).ask()
