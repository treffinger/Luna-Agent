from pathlib import Path

import yaml

from shared_models.config import Config

CONFIG_PATH = Path("/app/config.yml")


class ConfigLoader:
    @staticmethod
    def load() -> Config:
        with CONFIG_PATH.open(encoding="utf-8-sig") as file:
            data = yaml.safe_load(file)
        return Config.model_validate({} if data is None else data)
