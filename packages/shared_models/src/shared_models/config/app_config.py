import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, SecretStr, field_validator

type Language = Literal["de", "en"]


SCRYPT_HASH = re.compile(r"scrypt:\d+:\d+:\d+\$[^$\s]+\$[0-9a-f]+")


class AppConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    language: Language
    password_hash: SecretStr = Field(alias="password-hash")
    push_contact: str = Field(default="", pattern=r"^((mailto:|https://)\S+)?$", alias="push-contact")

    @field_validator("password_hash")
    @classmethod
    def _check_scrypt(cls, value: SecretStr) -> SecretStr:
        if not SCRYPT_HASH.fullmatch(value.get_secret_value()):
            raise ValueError(
                "'password-hash' must be a Werkzeug scrypt hash (scrypt:N:r:p$salt$hash), create it with chat_app/src/hash_password.py."
            )
        return value
