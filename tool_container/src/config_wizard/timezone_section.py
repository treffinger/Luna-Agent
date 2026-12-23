from typing import Any, override
from zoneinfo import ZoneInfo

from rich.console import Console
from rich.prompt import Prompt

from config_wizard.config_section import ConfigSection

DEFAULT_TIMEZONE = "UTC"


class TimezoneSection(ConfigSection):
    @property
    @override
    def key(self) -> str:
        return "timezone"

    @property
    @override
    def title(self) -> str:
        return "Time zone"

    @override
    def ask(self, console: Console, config: dict[str, Any]) -> str | None:
        while True:
            value = Prompt.ask(
                "Which time zone should be used? (e.g. Europe/Berlin)", default=DEFAULT_TIMEZONE, console=console
            )
            try:
                ZoneInfo(value)
            except (KeyError, ValueError):
                console.print("[red]Unknown time zone.[/red]")
                continue
            return None if value == DEFAULT_TIMEZONE else value
