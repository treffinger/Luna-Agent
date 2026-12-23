from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints, field_validator

Option = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class Choice(BaseModel):
    multiple: bool
    options: list[Option] = Field(min_length=2)

    @field_validator("options")
    @classmethod
    def _unique(cls, options: list[str]) -> list[str]:
        if len(set(options)) != len(options):
            raise ValueError("options must be unique")
        return options

    def accepts(self, selected: list[str]) -> bool:
        if not selected or len(set(selected)) != len(selected) or not set(selected) <= set(self.options):
            return False
        return self.multiple or len(selected) == 1
