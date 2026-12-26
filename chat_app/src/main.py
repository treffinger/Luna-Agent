import hmac
from datetime import timedelta
from pathlib import Path

from flask import Flask
from packaging.version import Version

import broker
from auth import Authenticator, require_login
from chat_history import ChatLog
from clock import Clock
from config import ConfigLoader
from endpoints import (
    ChoiceAnswerView,
    FilesView,
    HistoryView,
    IndexView,
    LoginView,
    LogoutView,
    McpCallbackView,
    McpLoginView,
    McpLogoutView,
    McpToolPermissionView,
    McpToolsView,
    MessagesView,
    PresenceView,
    PushSubscriptionView,
    ScheduledSubagentsView,
    ServiceWorkerView,
    SessionView,
    StreamView,
    SubagentBrowserView,
    SubagentCalendarView,
    SubagentTerminalView,
    UpdateView,
)
from incoming_dispatcher import IncomingDispatcher
from push import PUSH_PATH, NotificationBuilder, PresenceTracker, PushNotifier, SubscriptionStore, VapidKeys
from runtime_client import RuntimeClient
from stream_hub import hub
from update_checker import UpdateChecker

RUNTIME_API_URL = "http://agent-runtime:8003/api"
VERSION_PATH = Path("/app/VERSION")

config = ConfigLoader.load()
Clock.timezone = config.timezone
app_config = config.app
password_hash = app_config.password_hash.get_secret_value()
chat_log = ChatLog(broker.INCOMING_QUEUE)
runtime = RuntimeClient(RUNTIME_API_URL, app_config.runtime_api_token.get_secret_value())
update_checker = UpdateChecker(Version(VERSION_PATH.read_text(encoding="utf-8")))

subscriptions: SubscriptionStore | None = None
presence: PresenceTracker | None = None
vapid_keys: VapidKeys | None = None
notifier: PushNotifier | None = None
if app_config.push_contact:
    subscriptions = SubscriptionStore(PUSH_PATH / "subscriptions.json")
    presence = PresenceTracker()
    vapid_keys = VapidKeys(PUSH_PATH / "vapid_private.pem")
    notifier = PushNotifier(
        app_config.push_contact, vapid_keys, subscriptions, presence, NotificationBuilder(app_config.language)
    )

dispatcher = IncomingDispatcher(chat_log, hub, notifier)

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024
app.config["SECRET_KEY"] = hmac.digest(password_hash.encode(), b"chat-app-session", "sha256")
app.config["SESSION_COOKIE_SECURE"] = True
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(days=30)

app.before_request(require_login)

app.add_url_rule("/", view_func=IndexView.as_view("index"))
app.add_url_rule("/sw.js", view_func=ServiceWorkerView.as_view("service_worker"))
app.add_url_rule(
    "/api/session",
    view_func=SessionView.as_view("session", app_config.language, vapid_keys.public_key if vapid_keys else None),
)
app.add_url_rule("/api/login", view_func=LoginView.as_view("login", Authenticator(password_hash)))
app.add_url_rule("/api/logout", view_func=LogoutView.as_view("logout", subscriptions))
app.add_url_rule("/api/history", view_func=HistoryView.as_view("history", chat_log))
app.add_url_rule("/messages", view_func=MessagesView.as_view("messages", chat_log))
app.add_url_rule("/api/messages/<message_id>/answer", view_func=ChoiceAnswerView.as_view("choice_answer", chat_log))
app.add_url_rule("/stream", view_func=StreamView.as_view("stream", chat_log))
app.add_url_rule("/files/<uuid:file_id>/<name>", view_func=FilesView.as_view("files"))
app.add_url_rule("/api/mcp/<name>/login", view_func=McpLoginView.as_view("mcp_login", runtime))
app.add_url_rule("/api/mcp/<name>/logout", view_func=McpLogoutView.as_view("mcp_logout", runtime))
app.add_url_rule("/api/mcp/callback", view_func=McpCallbackView.as_view("mcp_callback", app_config.language, runtime))
app.add_url_rule("/api/mcp/<name>/tools", view_func=McpToolsView.as_view("mcp_tools", runtime))
app.add_url_rule(
    "/api/mcp/<name>/tools/<path:tool>", view_func=McpToolPermissionView.as_view("mcp_tool_permission", runtime)
)
app.add_url_rule("/api/subagents/scheduled", view_func=ScheduledSubagentsView.as_view("scheduled_subagents", runtime))
app.add_url_rule("/api/subagents/calendar", view_func=SubagentCalendarView.as_view("subagent_calendar", runtime))
app.add_url_rule(
    "/api/subagents/<uuid:agent_id>/terminal", view_func=SubagentTerminalView.as_view("subagent_terminal", runtime)
)
app.add_url_rule(
    "/api/subagents/<uuid:agent_id>/browser", view_func=SubagentBrowserView.as_view("subagent_browser", runtime)
)
app.add_url_rule("/api/update", view_func=UpdateView.as_view("update", update_checker))

if subscriptions is not None and presence is not None:
    app.add_url_rule(
        "/api/push/subscription", view_func=PushSubscriptionView.as_view("push_subscription", subscriptions)
    )
    app.add_url_rule("/api/presence", view_func=PresenceView.as_view("presence", presence))

if __name__ == "__main__":
    broker.subscribe(dispatcher.dispatch)
    app.run(threaded=True)
