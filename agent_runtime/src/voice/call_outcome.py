from typing import Literal

from pydantic import BaseModel, Field


class CallOutcome(BaseModel):
    outcome: Literal["success", "partial", "failed"] = Field(description="Whether the task of the call was fulfilled")
    summary: str = Field(
        description="What was said and agreed on, with all details that matter for the task, such as names, times and numbers"
    )
