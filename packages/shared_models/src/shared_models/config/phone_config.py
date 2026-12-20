from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, SecretStr

from .provider_config import ProviderConfig

type AllowedNumber = Annotated[str, Field(pattern=r"^\+[1-9]\d*\*?$")]


class PhoneConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    openai_api_key: SecretStr = Field(min_length=1, alias="openai-api-key")
    ari_password: SecretStr = Field(min_length=1, alias="ari-password")
    provider: ProviderConfig
    allowed_numbers: tuple[AllowedNumber, ...] = Field(default=(), alias="allowed-numbers")
    max_call_seconds: int = Field(default=300, ge=30, le=1800, alias="max-call-seconds")
    voice: str = "juni"
    delegation_model: str = Field(alias="delegation-model")
    delegation_model_api_key: SecretStr = Field(min_length=1, alias="delegation-model-api-key")
