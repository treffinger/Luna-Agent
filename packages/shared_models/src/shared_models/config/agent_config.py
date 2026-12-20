from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, SecretStr

type HttpUrlString = Annotated[str, Field(pattern=r"^https?://\S+$")]
type ReasoningEffort = Literal["minimal", "low", "medium", "high", "xhigh", "max"]


class AgentConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    model: str = Field(min_length=1)
    llm_api_key: SecretStr = Field(alias="llm-api-key")
    endpoint: HttpUrlString | None = None
    reasoning_effort: ReasoningEffort = Field(alias="reasoning-effort")
    mcp_servers: tuple[HttpUrlString, ...] = Field(default=(), alias="mcp-servers")
