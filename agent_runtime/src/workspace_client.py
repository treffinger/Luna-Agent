import requests

from shared_models.chat_elements import Attachment
from shared_models.subagents import TerminalState


class WorkspaceClient:
    def __init__(self, base_url: str) -> None:
        self._base_url = base_url

    def share_file(self, path: str) -> Attachment:
        response = requests.post(f"{self._base_url}/share-file", json={"path": path}, timeout=60)
        if response.status_code == 400:
            raise ValueError(response.json()["error"])
        response.raise_for_status()
        return Attachment.model_validate(response.json())

    def read_image(self, path: str) -> tuple[str, bytes]:
        response = requests.post(f"{self._base_url}/read-image", json={"path": path}, timeout=60)
        if response.status_code == 400:
            raise ValueError(response.json()["error"])
        response.raise_for_status()
        return response.headers["Content-Type"], response.content

    def get_terminal_state(self, agent_id: str) -> TerminalState | None:
        response = requests.get(f"{self._base_url}/shells/{agent_id}", timeout=10)
        if response.status_code == 404:
            return None
        response.raise_for_status()
        return TerminalState.model_validate_json(response.content)

    def close_shell(self, agent_id: str) -> None:
        response = requests.delete(f"{self._base_url}/shells/{agent_id}", timeout=10)
        if response.status_code != 404:
            response.raise_for_status()
