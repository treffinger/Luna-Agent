from collections.abc import Callable, Sequence

from shared_models.agent_activity import AgentView
from tools import BaseTool

from .browser_page_tracker import BrowserPageTracker
from .observed_tool import ObservedTool


class AgentObserver:
    def __init__(self, browser_pages: BrowserPageTracker, on_change: Callable[[], None]) -> None:
        self._browser_pages = browser_pages
        self._on_change = on_change
        self._views: list[AgentView] = []

    @property
    def views(self) -> list[AgentView]:
        return self._views

    @property
    def browser_pages(self) -> BrowserPageTracker:
        return self._browser_pages

    def observe_terminal(self, tools: Sequence[BaseTool]) -> list[BaseTool]:
        return [ObservedTool(tool, lambda: self._report_use("terminal")) for tool in tools]

    def observe_browser(self, tools: Sequence[BaseTool]) -> list[BaseTool]:
        return [
            ObservedTool(tool, lambda: self._report_use("browser"), self._browser_pages.update_after) for tool in tools
        ]

    def _report_use(self, view: AgentView) -> None:
        if self._views and self._views[0] == view:
            return
        self._views = [view, *(other for other in self._views if other != view)]
        self._on_change()
