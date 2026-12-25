import requests
from packaging.version import Version

from models.update import Release, UpdateStatus

LATEST_RELEASE_URL = "https://api.github.com/repos/treffinger/Luna-Agent/releases/latest"
TIMEOUT_SECONDS = 5


class UpdateChecker:
    def __init__(self, installed: Version) -> None:
        self._installed = installed

    def check(self) -> UpdateStatus:
        response = requests.get(
            LATEST_RELEASE_URL, headers={"Accept": "application/vnd.github+json"}, timeout=TIMEOUT_SECONDS
        )
        if response.status_code == 404:
            return UpdateStatus(available=False)
        response.raise_for_status()

        release = Release.model_validate_json(response.content)
        latest = Version(release.tag_name)
        if latest <= self._installed:
            return UpdateStatus(available=False)
        return UpdateStatus(available=True, version=str(latest), url=release.html_url)
