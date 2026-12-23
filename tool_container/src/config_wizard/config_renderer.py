from typing import Any

import yaml

from config_wizard.double_quoted_dumper import DoubleQuotedDumper

HEADER = "# config.yml contains credentials. Secure it against unauthorized access.\n\n"


class ConfigRenderer:
    def render(self, config: dict[str, Any]) -> str:
        body = yaml.dump(config, Dumper=DoubleQuotedDumper, sort_keys=False, allow_unicode=True, width=float("inf"))
        return HEADER + body
