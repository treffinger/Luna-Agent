from threading import Event, Thread
from typing import Callable

from logger import logger
from message_broker import MessageBroker
from models.subagent import Subagent
from shared_models.agent_activity import Action, ActiveSubagent, CallActivity, OrchestratorStatus, SubagentActivity
from shared_models.mcp import McpServerState, McpServerStates

INTERVAL_SECONDS = 10
TTL_SECONDS = 30


class StatusPublisher:
    def __init__(
        self,
        message_broker: MessageBroker,
        snapshot: Callable[[], list[Subagent]],
        orchestrator_visible_action: Callable[[], Action | None],
        is_call_active: Callable[[], bool],
        mcp_server_states: Callable[[], list[McpServerState]],
    ) -> None:
        self._message_broker = message_broker
        self._snapshot = snapshot
        self._orchestrator_visible_action = orchestrator_visible_action
        self._is_call_active = is_call_active
        self._mcp_server_states = mcp_server_states
        self._changed = Event()

    def start(self) -> None:
        Thread(target=self._run, daemon=True).start()

    def notify(self) -> None:
        self._changed.set()

    def _run(self) -> None:
        while True:
            self._changed.clear()
            try:
                self._publish()
            except Exception as e:
                logger.error("Could not publish the status.", exc_info=e)
            self._changed.wait(INTERVAL_SECONDS)

    def _publish(self) -> None:
        activity = SubagentActivity(
            subagents=[
                ActiveSubagent(
                    agent_id=subagent.agent_id,
                    user_facing_title=subagent.user_facing_title,
                    busy=subagent.agent.is_busy,
                    action=subagent.agent.current_action,
                    views=subagent.observer.views,
                )
                for subagent in self._snapshot()
            ]
        )
        status = OrchestratorStatus(action=self._orchestrator_visible_action())
        call = CallActivity(active=self._is_call_active())
        self._message_broker.publish_status(activity, TTL_SECONDS)
        self._message_broker.publish_status(status, TTL_SECONDS)
        self._message_broker.publish_status(call, TTL_SECONDS)
        self._message_broker.publish_status(McpServerStates(servers=self._mcp_server_states()), TTL_SECONDS)
