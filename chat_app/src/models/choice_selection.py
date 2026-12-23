from pydantic import BaseModel


class ChoiceSelection(BaseModel):
    selected: list[str]
