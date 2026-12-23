from typing import Any, override

from rich.console import Console
from rich.prompt import Confirm

from config_wizard.config_section import ConfigSection
from config_wizard.mcp_servers_section import McpServersSection
from config_wizard.question import Question
from config_wizard.section_form import SectionForm
from shared_models.config import AgentConfig


class AgentSection(ConfigSection):
    @property
    @override
    def key(self) -> str:
        return "agent"

    @property
    @override
    def title(self) -> str:
        return "Language model and tools"

    @override
    def ask(self, console: Console, config: dict[str, Any]) -> dict[str, Any]:
        questions = [
            Question(
                "model",
                "Which model should the agents use? (LiteLLM notation: provider/model-name)",
                default="anthropic/claude-sonnet-5-5",
            ),
            Question(
                "reasoning-effort",
                "How much reasoning effort should the model use?",
                default="high",
                choices=("minimal", "low", "medium", "high", "xhigh", "max"),
            ),
            Question("llm-api-key", "What is the API key of the model provider?", secret=True),
        ]
        if Confirm.ask(
            "Would you like to change advanced options (custom endpoint, compression threshold)?",
            default=False,
            console=console,
        ):
            questions += [
                Question(
                    "endpoint",
                    "Which base URL should the API use? (leave empty for the default of the provider)",
                ),
                Question(
                    "compression-threshold",
                    "At how many tokens should the history of an agent be summarized? "
                    "(at least 50,000, leave empty for 150,000)",
                    convert=int,
                ),
            ]
        agent = SectionForm(console, AgentConfig, questions).ask()

        servers = McpServersSection(console).ask()
        if servers:
            agent["mcp-servers"] = servers
        return agent
