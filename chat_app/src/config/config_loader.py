import sys
from pathlib import Path

import yaml
from pydantic import ValidationError

from shared_models.config import Config

CONFIG_PATH = Path("/app/config.yml")


class ConfigLoader:
    @staticmethod
    def load() -> Config:
        with CONFIG_PATH.open(encoding="utf-8-sig") as file:
            data = yaml.safe_load(file)
        try:
            return Config.model_validate({} if data is None else data)
        except ValidationError as error:
            sys.exit(f"Invalid {CONFIG_PATH.name}:\n{error}")
