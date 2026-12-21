from zoneinfo import ZoneInfo

from pydantic import BaseModel, ConfigDict

from .agent_config import AgentConfig
from .app_config import AppConfig
from .phone_config import PhoneConfig


class Config(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)

    agent: AgentConfig
    app: AppConfig
    phone: PhoneConfig | None = None
    timezone: ZoneInfo = ZoneInfo("UTC")
