from shell import Shell


class ShellPool:
    def __init__(self) -> None:
        self._shells: dict[str, Shell] = {}

    def get(self, agent_id: str) -> Shell:
        return self._shells.setdefault(agent_id, Shell())

    def find(self, agent_id: str) -> Shell | None:
        return self._shells.get(agent_id)

    def close(self, agent_id: str) -> bool:
        shell = self._shells.pop(agent_id, None)
        if shell is None:
            return False
        shell.close()
        return True
