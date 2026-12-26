from threading import Thread

from flask import Flask
from waitress.server import create_server

from external_mcp import McpServerRegistry
from observation import SubagentMonitor
from schedule import SchedulePlanner

from .bearer_token_check import BearerTokenCheck
from .endpoints import (
    McpCallbackView,
    McpLoginView,
    McpLogoutView,
    McpToolPermissionView,
    McpToolsView,
    ScheduledSubagentsView,
    SubagentBrowserView,
    SubagentCalendarView,
    SubagentTerminalView,
)

HOST = "0.0.0.0"
PORT = 8003
THREADS = 16


class RuntimeApi:
    def __init__(
        self, mcp_servers: McpServerRegistry, planner: SchedulePlanner, monitor: SubagentMonitor, token: str
    ) -> None:
        self._app = Flask(__name__)
        self._app.before_request(BearerTokenCheck(token))
        self._app.add_url_rule(
            "/api/mcp/servers/<name>/login", view_func=McpLoginView.as_view("mcp_login", mcp_servers)
        )
        self._app.add_url_rule(
            "/api/mcp/servers/<name>/logout", view_func=McpLogoutView.as_view("mcp_logout", mcp_servers)
        )
        self._app.add_url_rule("/api/mcp/callback", view_func=McpCallbackView.as_view("mcp_callback", mcp_servers))
        self._app.add_url_rule(
            "/api/mcp/servers/<name>/tools", view_func=McpToolsView.as_view("mcp_tools", mcp_servers)
        )
        self._app.add_url_rule(
            "/api/mcp/servers/<name>/tools/<path:tool>",
            view_func=McpToolPermissionView.as_view("mcp_tool_permission", mcp_servers),
        )
        self._app.add_url_rule(
            "/api/subagents/scheduled", view_func=ScheduledSubagentsView.as_view("scheduled_subagents", planner)
        )
        self._app.add_url_rule(
            "/api/subagents/calendar", view_func=SubagentCalendarView.as_view("subagent_calendar", planner)
        )
        self._app.add_url_rule(
            "/api/subagents/<agent_id>/terminal",
            view_func=SubagentTerminalView.as_view("subagent_terminal", monitor),
        )
        self._app.add_url_rule(
            "/api/subagents/<agent_id>/browser", view_func=SubagentBrowserView.as_view("subagent_browser", monitor)
        )

    def start(self) -> None:
        server = create_server(self._app, host=HOST, port=PORT, threads=THREADS)
        Thread(target=server.run, daemon=True).start()
