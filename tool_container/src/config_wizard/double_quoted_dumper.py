from typing import override

import yaml


class DoubleQuotedDumper(yaml.SafeDumper):
    @override
    def choose_scalar_style(self) -> str:
        style = super().choose_scalar_style()
        return '"' if style == "'" else style
