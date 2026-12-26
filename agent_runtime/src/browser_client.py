import requests

from shared_models.subagents import BrowserFrame


class BrowserClient:
    def __init__(self, base_url: str) -> None:
        self._base_url = base_url

    def get_frame(self, page_id: str, after: int | None) -> BrowserFrame | None:
        params = {} if after is None else {"after": after}
        response = requests.get(f"{self._base_url}/pages/{page_id}/frame", params=params, timeout=10)
        if response.status_code == 404:
            return None
        response.raise_for_status()
        return BrowserFrame.model_validate_json(response.content)
