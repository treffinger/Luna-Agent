import requests

from shared_models.chat_elements import Attachment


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
