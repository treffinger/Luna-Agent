from datetime import timedelta
from pathlib import Path
from threading import Thread
from uuid import uuid4

import litellm
from requests import RequestException

from agent import Agent, ContextCompressor, LanguageModel
from api import RuntimeApi
from browser_client import BrowserClient
from clock import Clock
from context_renderer import ContextRenderer
from external_mcp import McpServerRegistry, McpTokenStore, ToolPermissionStore
from hooks import CronHook, HeartbeatHook, TimeHook
from loaders import ConfigLoader, SkillLoader
from logger import logger
from mcp_connection import McpSession
from memory import MemoryStore, MemoryStoreError
from message_broker import STATUS_QUEUE, CommunicationPolicy, MessageBroker
from models.definitions import SubagentDefinition
from models.events import Heartbeat, Restart, SubagentEvent, SubagentSummary
from models.subagent import Subagent
from observation import AgentObserver, BrowserPageTracker, SubagentMonitor
from persistence import AgentRepository
from schedule import SchedulePlanner
from shared_models.agent_activity import Action
from shared_models.subagents import AGENT_ID_META_KEY
from status_publisher import StatusPublisher
from tools import (
    AskUser,
    BaseTool,
    CreateMemory,
    CreateMemoryFile,
    DeleteHook,
    DeleteMemoryFile,
    DeleteSubagent,
    InvokeSubagent,
    ListSubagents,
    LoadMemoryFile,
    McpTool,
    ReactToMessage,
    ReplaceMemory,
    SendFile,
    SendMessage,
    SetMemoryFileDescription,
    StartCall,
    ViewImage,
)
from voice.ari_client import AriClient
from voice.call_manager import CallManager
from workspace_client import WorkspaceClient

TERMINAL_WORKSPACE_URL = "http://terminal-workspace:8000"
TERMINAL_WORKSPACE_API_URL = f"{TERMINAL_WORKSPACE_URL}/api"
TERMINAL_WORKSPACE_MCP_URL = f"{TERMINAL_WORKSPACE_URL}/mcp"
BROWSER_MCP_URL = "http://browser:8001/mcp"
BROWSER_LIVE_VIEW_URL = "http://browser:8004"
ASTERISK_HOST = "asterisk:8002"
ARI_USER = "voice"
ORCHESTRATOR_AGENT_ID = "00000000-0000-0000-0000-000000000000"
USER_ID = "11111111-1111-1111-1111-111111111111"
ACTIVE_WINDOW_SECONDS = 120
HEARTBEAT_MIN_INTERVAL = timedelta(minutes=15)
HEARTBEAT_MAX_INTERVAL = timedelta(minutes=20)


class Supervisor:
    def __init__(self) -> None:
        self._config = ConfigLoader.load()
        Clock.timezone = self._config.timezone
        self._agent_threads: list[Thread] = []
        self._message_broker = MessageBroker(CommunicationPolicy(ORCHESTRATOR_AGENT_ID, {USER_ID, STATUS_QUEUE}))
        self._skill_loader = SkillLoader()
        self._memory_store = MemoryStore()
        self._agent_repository = AgentRepository()
        self._workspace_client = WorkspaceClient(TERMINAL_WORKSPACE_API_URL)
        self._language_model = LanguageModel(self._config.agent)
        self._compressor = ContextCompressor(
            self._language_model, self._load_prompt(["compression"]), self._config.agent.compression_threshold
        )
        self._subagents: dict[str, Subagent] = {}
        self._orchestrator: Agent | None = None
        self._status_publisher = StatusPublisher(
            self._message_broker,
            self.list_active_subagents,
            self.get_orchestrator_visible_action,
            lambda: self._call_manager is not None and self._call_manager.is_call_active,
            lambda: self._mcp_servers.states(),
        )
        self._mcp_servers = McpServerRegistry(
            self._config.agent.mcp_servers, McpTokenStore(), ToolPermissionStore(), self._status_publisher.notify
        )
        self._call_manager = self._create_call_manager()

    def start(self) -> None:
        self._register_model()
        if self._call_manager:
            self._call_manager.start()
        self._mcp_servers.start()
        RuntimeApi(
            self._mcp_servers,
            SchedulePlanner(self.list_subagents),
            SubagentMonitor(self.get_subagent, self._workspace_client, BrowserClient(BROWSER_LIVE_VIEW_URL)),
            self._config.app.runtime_api_token.get_secret_value(),
        ).start()
        self._start_agents()
        self._status_publisher.start()

    def _start_agents(self) -> None:
        self._orchestrator = self._create_orchestrator()
        self._subagents = {
            definition.agent_id: self._create_subagent(definition)
            for definition in self._agent_repository.load_subagents()
        }
        agents = [self._orchestrator, *(subagent.agent for subagent in self._subagents.values())]
        restart_instructions = self._load_prompt(["restart_instructions"])

        for agent in agents:
            if agent.has_history:
                agent.add_event_to_queue(Restart(instructions=restart_instructions))

        for subagent in self._subagents.values():
            self._start_hook(subagent)

        self._start_heartbeat(self._orchestrator)

        for agent in agents:
            self._start_thread(agent)

    def _start_thread(self, agent: Agent) -> None:
        thread = Thread(target=agent.run)
        thread.start()
        self._agent_threads.append(thread)

    def _start_heartbeat(self, orchestrator: Agent) -> None:
        instructions = self._load_prompt(["heartbeat_instructions"])
        heartbeat = HeartbeatHook(HEARTBEAT_MIN_INTERVAL, HEARTBEAT_MAX_INTERVAL)
        heartbeat.start(lambda: orchestrator.add_event_to_queue(self._create_heartbeat(instructions)))

    def _create_call_manager(self) -> CallManager | None:
        if not self._config.phone:
            return None

        return CallManager(
            self._config.phone,
            AriClient(ASTERISK_HOST, ARI_USER, self._config.phone.ari_password.get_secret_value()),
            self._message_broker,
            self._status_publisher.notify,
        )

    def _register_model(self) -> None:
        config = self._config.agent
        model, provider, _, _ = litellm.get_llm_provider(model=config.model, api_base=config.endpoint)
        litellm.register_model(
            {
                f"{provider}/{model}": {
                    "litellm_provider": provider,
                    "supports_function_calling": True,
                    "supports_reasoning": True,
                }
            }
        )

    def _create_orchestrator(self) -> Agent:
        prompt = self._load_prompt(
            ["orchestrator", "messaging", "heartbeat", "restart", "rules", "memories", "skills_orchestrator"]
        ).format(
            skills=ContextRenderer.render_skills(self._skill_loader.load()),
            memories=self._render_memory_overview(),
        )
        return Agent(
            id=ORCHESTRATOR_AGENT_ID,
            prompt=prompt,
            tools=[
                SendMessage(self._message_broker, ORCHESTRATOR_AGENT_ID),
                ReactToMessage(self._message_broker, ORCHESTRATOR_AGENT_ID, USER_ID),
                AskUser(self._message_broker, ORCHESTRATOR_AGENT_ID, USER_ID),
                SendFile(self._message_broker, ORCHESTRATOR_AGENT_ID, USER_ID, self._workspace_client),
                ViewImage(self._workspace_client),
                InvokeSubagent(self),
                ListSubagents(self),
                DeleteHook(self),
                DeleteSubagent(self),
                *self._get_memory_tools(),
                *self._load_terminal_tools(ORCHESTRATOR_AGENT_ID),
                *McpTool.load(McpSession(BROWSER_MCP_URL)),
            ],
            default_recipient=USER_ID,
            message_broker=self._message_broker,
            language_model=self._language_model,
            compressor=self._compressor,
            store=self._agent_repository.get_store(ORCHESTRATOR_AGENT_ID),
            user_id=USER_ID,
            on_activity_change=self._status_publisher.notify,
            external_tools=self._mcp_servers.create_agent_tools(),
        )

    def _create_heartbeat(self, instructions: str) -> Heartbeat:
        return Heartbeat(
            instructions=instructions,
            subagents=[
                SubagentSummary(
                    agent_id=subagent.agent_id,
                    description=subagent.description,
                    cron=subagent.cron,
                    time=subagent.time,
                )
                for subagent in self.list_subagents()
            ],
            connected_mcp_servers=[state.name for state in self._mcp_servers.states() if state.status == "connected"],
        )

    def _load_terminal_tools(self, agent_id: str) -> list[McpTool]:
        return McpTool.load(McpSession(TERMINAL_WORKSPACE_MCP_URL), {AGENT_ID_META_KEY: agent_id})

    def invoke_subagent(
        self, task: str, description: str, user_facing_title: str, cron: str | None, time: str | None
    ) -> str:
        subagent = self._create_subagent(
            SubagentDefinition(
                agent_id=str(uuid4()),
                description=description,
                user_facing_title=user_facing_title,
                task=task,
                cron=cron,
                time=time,
            )
        )
        subagent.store.save_definition(subagent)
        self._subagents[subagent.agent_id] = subagent
        if cron or time:
            self._start_hook(subagent)
        else:
            subagent.agent.add_event_to_queue(SubagentEvent(type="start"))
        self._start_thread(subagent.agent)

        return subagent.agent_id

    def _create_subagent(self, definition: SubagentDefinition) -> Subagent:
        agent_id = definition.agent_id
        store = self._agent_repository.get_store(agent_id)
        prompt = self._load_prompt(
            ["subagent", "messaging", "reporting", "events", "restart", "memories", "skills_subagent"]
        ).format(
            orchestrator_id=ORCHESTRATOR_AGENT_ID,
            skills=ContextRenderer.render_skills(self._skill_loader.load()),
            memories=self._render_memory_overview(),
        )
        browser_session = McpSession(BROWSER_MCP_URL)
        observer = AgentObserver(BrowserPageTracker(browser_session), self._status_publisher.notify)
        agent = Agent(
            id=agent_id,
            prompt=f"{prompt}\n# Task\n\n{definition.task}",
            tools=[
                SendMessage(self._message_broker, agent_id),
                StartCall(self._call_manager, agent_id),
                ViewImage(self._workspace_client),
                *self._get_memory_tools(),
                *observer.observe_terminal(self._load_terminal_tools(agent_id)),
                *observer.observe_browser(McpTool.load(browser_session)),
            ],
            default_recipient=ORCHESTRATOR_AGENT_ID,
            message_broker=self._message_broker,
            language_model=self._language_model,
            compressor=self._compressor,
            store=store,
            on_activity_change=self._status_publisher.notify,
            external_tools=self._mcp_servers.create_agent_tools(),
        )
        return Subagent(**definition.model_dump(), agent=agent, store=store, observer=observer)

    def _start_hook(self, subagent: Subagent) -> None:
        if subagent.cron:
            subagent.hook = CronHook(subagent.cron)
        elif subagent.time:
            subagent.hook = TimeHook(subagent.time)
        else:
            return
        subagent.hook.start(lambda event: self._handle_hook_event(subagent, event))

    def _handle_hook_event(self, subagent: Subagent, event: SubagentEvent) -> None:
        subagent.agent.add_event_to_queue(event)
        if event.type == "time":
            self._clear_hook(subagent)

    def _clear_hook(self, subagent: Subagent) -> None:
        subagent.hook = None
        subagent.cron = None
        subagent.time = None
        subagent.store.save_definition(subagent)

    def list_subagents(self) -> list[Subagent]:
        return list(self._subagents.values())

    def get_subagent(self, agent_id: str) -> Subagent | None:
        return self._subagents.get(agent_id)

    def list_active_subagents(self) -> list[Subagent]:
        active = []
        for subagent in list(self._subagents.values()):
            seconds_idle = subagent.agent.seconds_idle
            if seconds_idle is not None and seconds_idle < ACTIVE_WINDOW_SECONDS:
                active.append(subagent)
        return active

    def get_orchestrator_visible_action(self) -> Action | None:
        if not self._orchestrator or not self._orchestrator.is_handling_message:
            return None
        return self._orchestrator.current_action

    def delete_hook(self, agent_id: str) -> bool:
        subagent = self._subagents.get(agent_id)
        hook = subagent.hook if subagent else None
        if subagent is None or hook is None:
            return False
        hook.stop()
        self._clear_hook(subagent)
        return True

    def delete_subagent(self, agent_id: str) -> bool:
        subagent = self._subagents.pop(agent_id, None)
        if subagent is None:
            return False

        hook = subagent.hook
        if hook:
            hook.stop()

        subagent.agent.stop()
        subagent.store.delete()
        self._close_shell(agent_id)
        self._status_publisher.notify()
        return True

    def _close_shell(self, agent_id: str) -> None:
        try:
            self._workspace_client.close_shell(agent_id)
        except RequestException as e:
            logger.warning(f'Could not close the shell of agent "{agent_id}": {e}')

    def _load_prompt(self, prompt_parts: list[str]) -> str:
        path = Path(__file__).parent / "resources/prompts"
        parts = []
        for part in prompt_parts:
            with (path / f"{part}.txt").open() as file:
                parts.append(file.read())
        return "\n".join(parts).strip()

    def _render_memory_overview(self) -> str:
        try:
            memory_files = self._memory_store.list_files()
        except MemoryStoreError as error:
            logger.warning(error)
            memory_files = []
        return ContextRenderer.render_memories(memory_files)

    def _get_memory_tools(self) -> list[BaseTool]:
        return [
            LoadMemoryFile(self._memory_store),
            CreateMemory(self._memory_store),
            ReplaceMemory(self._memory_store),
            CreateMemoryFile(self._memory_store),
            DeleteMemoryFile(self._memory_store),
            SetMemoryFileDescription(self._memory_store),
        ]
