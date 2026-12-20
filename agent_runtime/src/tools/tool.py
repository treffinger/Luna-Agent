import json
from abc import abstractmethod
from typing import override

from pydantic import BaseModel, ValidationError

from models import ContentPart

from .base_tool import BaseTool


class Tool[ArgsT: BaseModel](BaseTool):
    def __init__(self, name: str, description: str, args_model: type[ArgsT]) -> None:
        self.name = name
        self.description = description
        self._args_model = args_model

    @property
    @override
    def schema(self) -> dict:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self._args_model.model_json_schema(),
            },
        }

    @override
    def run(self, raw_args: str) -> str | list[ContentPart]:
        try:
            args = self._args_model.model_validate_json(raw_args)
        except ValidationError as e:
            return json.dumps({"error": "Invalid arguments provided"})
        return self._main(args)

    @abstractmethod
    def _main(self, args: ArgsT) -> str | list[ContentPart]: ...
