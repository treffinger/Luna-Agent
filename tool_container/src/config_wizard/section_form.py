from typing import Any

from pydantic import BaseModel, ValidationError
from rich.console import Console
from rich.prompt import Prompt

from config_wizard.question import Question


class SectionForm:
    def __init__(
        self, console: Console, model: type[BaseModel], questions: list[Question], fixed: dict[str, Any] | None = None
    ) -> None:
        self._console = console
        self._model = model
        self._questions = questions
        self._fixed = fixed or {}

    def ask(self) -> dict[str, Any]:
        answers: dict[str, Any] = {}
        pending = self._questions
        while True:
            for question in pending:
                value = self._ask_question(question)
                if value is None:
                    answers.pop(question.key, None)
                else:
                    answers[question.key] = value
            result = {**answers, **self._fixed}
            try:
                self._model.model_validate(result)
            except ValidationError as error:
                pending = self._report(error)
                continue
            return result

    def _ask_question(self, question: Question) -> Any | None:
        text = f"{question.text} (input is hidden)" if question.secret else question.text
        while True:
            raw = Prompt.ask(
                text,
                default=question.default if question.default is not None else "",
                password=question.secret,
                choices=list(question.choices) if question.choices else None,
                show_default=question.default is not None,
                console=self._console,
            )
            if raw == "":
                return None
            try:
                return question.convert(raw)
            except ValueError:
                self._console.print("[red]This value is not valid.[/red]")

    def _report(self, error: ValidationError) -> list[Question]:
        keys: set[str] = set()
        whole_section = False
        for detail in error.errors(include_input=False, include_url=False):
            location = detail["loc"]
            if location:
                keys.add(str(location[0]))
                self._console.print(f"[red]{location[0]}: {detail['msg']}[/red]")
            else:
                whole_section = True
                self._console.print(f"[red]{detail['msg']}[/red]")
        pending = [question for question in self._questions if question.key in keys]
        if whole_section or not pending:
            return self._questions
        return pending
