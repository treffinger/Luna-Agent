from typing import Any, override

from pydantic import ValidationError
from rich.console import Console

from config_wizard import AgentSection, AppSection, ConfigRenderer, ConfigSection, PhoneSection, TimezoneSection
from shared_models.config import Config
from tools.tool import Tool


class GenerateConfigTool(Tool):
    def __init__(self) -> None:
        self._sections: list[ConfigSection] = [AgentSection(), AppSection(), TimezoneSection(), PhoneSection()]

    @property
    @override
    def name(self) -> str:
        return "Generate config"

    @property
    @override
    def description(self) -> str:
        return "Guides you through questions and creates a config.yml"

    @override
    def run(self, console: Console) -> None:
        config: dict[str, Any] = {}
        for number, section in enumerate(self._sections, start=1):
            console.rule(f"Step {number}/{len(self._sections)}: {section.title}")
            value = section.ask(console, config)
            if value is not None:
                config[section.key] = value
            console.print()

        try:
            Config.model_validate(config)
        except ValidationError as error:
            console.print("[red]The configuration is not valid:[/red]")
            for detail in error.errors(include_input=False, include_url=False):
                console.print(f"[red]{'.'.join(str(part) for part in detail['loc'])}: {detail['msg']}[/red]")
            return

        console.rule("Your config.yml")
        console.print(ConfigRenderer().render(config), markup=False, highlight=False, soft_wrap=True)
        console.print(
            "Save this as [bold]config.yml[/bold] in the project directory. It contains credentials: "
            "clear the scrollback of your terminal afterwards."
        )
