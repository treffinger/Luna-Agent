from threading import Thread

from flask import Flask
from waitress.server import create_server

from external_mcp import McpServerRegistry

from .bearer_token_check import BearerTokenCheck
from .endpoints import McpCallbackView, McpLoginView, McpLogoutView, McpToolPermissionView, McpToolsView

HOST = "0.0.0.0"
PORT = 8003


class RuntimeApi:
    def __init__(self, mcp_servers: McpServerRegistry, token: str) -> None:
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

    def start(self) -> None:
        server = create_server(self._app, host=HOST, port=PORT)
        Thread(target=server.run, daemon=True).start()
