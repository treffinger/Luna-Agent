from typing import Any, override

from rich.console import Console
from rich.prompt import Confirm

from config_wizard.config_section import ConfigSection
from config_wizard.converters import split_commas
from config_wizard.question import Question
from config_wizard.random_secret import random_secret
from config_wizard.section_form import SectionForm
from shared_models.config import PhoneConfig, ProviderConfig


class PhoneSection(ConfigSection):
    @property
    @override
    def key(self) -> str:
        return "phone"

    @property
    @override
    def title(self) -> str:
        return "Phone calls (optional)"

    @override
    def ask(self, console: Console, config: dict[str, Any]) -> dict[str, Any] | None:
        if not Confirm.ask("Would you like to set up phone calls?", default=False, console=console):
            return None

        console.print("\nCalls go to the telephone network through your SIP provider.")
        provider = SectionForm(
            console,
            ProviderConfig,
            [
                Question("server", "Which SIP server does your provider use? (e.g. sip.example.com)"),
                Question("username", "What is your SIP username?"),
                Question("password", "What is your SIP password?", secret=True),
                Question("caller-id", "Which number should be shown to the person you call? (optional)"),
                Question(
                    "external-address",
                    "What is the public address of the phone system? Only needed behind NAT (optional)",
                ),
            ],
        ).ask()

        questions = [
            Question("openai-api-key", "What is your OpenAI API key for the voice model?", secret=True),
            Question(
                "allowed-numbers",
                "Which numbers may be called, separated by commas? (e.g. +4930123456, +4989*, "
                "leave empty to block all calls)",
                convert=split_commas,
            ),
            Question(
                "max-call-seconds",
                "How long may a call last, in seconds? (30 to 1,800, leave empty for 300)",
                convert=int,
            ),
            Question("voice", "Which voice should the voice model use? (leave empty for juni)"),
            Question(
                "delegation-model",
                "Which model should support the voice model during a call? (LiteLLM notation)",
                default="anthropic/claude-haiku-5-5",
            ),
        ]
        fixed: dict[str, Any] = {"provider": provider, "ari-password": random_secret(64)}
        if Confirm.ask(
            "Would you like to use the API key of the agent model for the delegation model, too?",
            default=True,
            console=console,
        ):
            fixed["delegation-model-api-key"] = config["agent"]["llm-api-key"]
        else:
            questions.append(
                Question("delegation-model-api-key", "What is the API key of the delegation model?", secret=True)
            )

        phone = SectionForm(console, PhoneConfig, questions, fixed).ask()
        phone.setdefault("allowed-numbers", [])
        return phone
