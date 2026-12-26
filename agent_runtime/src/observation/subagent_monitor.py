from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

from browser_client import BrowserClient
from shared_models.subagents import BrowserFrame, TerminalState
from workspace_client import WorkspaceClient

if TYPE_CHECKING:
    from models.subagent import Subagent


class SubagentMonitor:
    def __init__(
        self,
        find_subagent: Callable[[str], Subagent | None],
        workspace_client: WorkspaceClient,
        browser_client: BrowserClient,
    ) -> None:
        self._find_subagent = find_subagent
        self._workspace_client = workspace_client
        self._browser_client = browser_client

    def get_terminal(self, agent_id: str) -> TerminalState | None:
        if self._find_subagent(agent_id) is None:
            return None
        return self._workspace_client.get_terminal_state(agent_id)

    def get_browser_frame(self, agent_id: str, after: int | None) -> BrowserFrame | None:
        subagent = self._find_subagent(agent_id)
        if subagent is None:
            return None

        pages = subagent.observer.browser_pages
        page_id = pages.page_id
        if page_id is None:
            return None

        frame = self._browser_client.get_frame(page_id, after)
        if frame is None:
            pages.forget(page_id)
        return frame
