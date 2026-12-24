from datetime import timedelta
from pathlib import Path
from threading import Thread
from uuid import uuid4

import litellm

from agent import Agent, ContextCompressor, LanguageModel
from api import RuntimeApi
from clock import Clock
from context_renderer import ContextRenderer
from external_mcp import McpServerRegistry, McpTokenStore, ToolPermissionStore
from hooks import CronHook, HeartbeatHook, TimeHook
from loaders import ConfigLoader, SkillLoader
from logger import logger
from mcp_connection import McpSession
from memory import MemoryStore, MemoryStoreError
from message_broker import STATUS_QUEUE, CommunicationPolicy, MessageBroker
from models.events import Heartbeat, SubagentEvent, SubagentSummary
from models.subagent import Subagent
from shared_models.agent_activity import Action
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
            self.get_orchestrator_current_action,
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
        RuntimeApi(self._mcp_servers, self._config.app.runtime_api_token.get_secret_value()).start()
        self._start_orchestrator_agent()
        self._status_publisher.start()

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

    def _start_orchestrator_agent(self) -> None:
        prompt = self._load_prompt(
            ["orchestrator", "messaging", "heartbeat", "rules", "memories", "skills_orchestrator"]
        ).format(
            skills=ContextRenderer.render_skills(self._skill_loader.load()),
            memories=self._render_memory_overview(),
        )
        agent = Agent(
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
                *McpTool.load(McpSession(TERMINAL_WORKSPACE_MCP_URL)),
                *McpTool.load(McpSession(BROWSER_MCP_URL)),
            ],
            default_recipient=USER_ID,
            message_broker=self._message_broker,
            language_model=self._language_model,
            compressor=self._compressor,
            user_id=USER_ID,
            on_activity_change=self._status_publisher.notify,
            external_tools=self._mcp_servers.create_agent_tools(),
        )
        self._orchestrator = agent
        thread = Thread(target=agent.run)
        thread.start()
        self._agent_threads.append(thread)
        heartbeat_instructions = self._load_prompt(["heartbeat_instructions"])
        heartbeat = HeartbeatHook(HEARTBEAT_MIN_INTERVAL, HEARTBEAT_MAX_INTERVAL)
        heartbeat.start(lambda: agent.add_event_to_queue(self._create_heartbeat(heartbeat_instructions)))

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

    def invoke_subagent(self, task: str, description: str, cron: str | None, time: str | None) -> str:
        agent_id = str(uuid4())
        prompt = self._load_prompt(
            ["subagent", "messaging", "reporting", "events", "memories", "skills_subagent"]
        ).format(
            orchestrator_id=ORCHESTRATOR_AGENT_ID,
            skills=ContextRenderer.render_skills(self._skill_loader.load()),
            memories=self._render_memory_overview(),
        )
        agent = Agent(
            id=agent_id,
            prompt=f"{prompt}\n# Task\n\n{task}",
            tools=[
                SendMessage(self._message_broker, agent_id),
                StartCall(self._call_manager, agent_id),
                ViewImage(self._workspace_client),
                *self._get_memory_tools(),
                *McpTool.load(McpSession(TERMINAL_WORKSPACE_MCP_URL)),
                *McpTool.load(McpSession(BROWSER_MCP_URL)),
            ],
            default_recipient=ORCHESTRATOR_AGENT_ID,
            message_broker=self._message_broker,
            language_model=self._language_model,
            compressor=self._compressor,
            on_activity_change=self._status_publisher.notify,
            external_tools=self._mcp_servers.create_agent_tools(),
        )
        thread = Thread(target=agent.run)
        thread.start()
        self._agent_threads.append(thread)

        subagent = Subagent(agent_id=agent_id, description=description, agent=agent)
        self._subagents[agent_id] = subagent

        if cron:
            subagent.cron = cron
            subagent.hook = CronHook(cron)
            subagent.hook.start(agent.add_event_to_queue)
        elif time:
            subagent.time = time
            subagent.hook = TimeHook(time)
            subagent.hook.start(agent.add_event_to_queue)
        else:
            agent.add_event_to_queue(SubagentEvent(type="start"))

        return agent_id

    def list_subagents(self) -> list[Subagent]:
        return list(self._subagents.values())

    def list_active_subagents(self) -> list[Subagent]:
        active = []
        for subagent in list(self._subagents.values()):
            seconds_idle = subagent.agent.seconds_idle
            if seconds_idle is not None and seconds_idle < ACTIVE_WINDOW_SECONDS:
                active.append(subagent)
        return active

    def get_orchestrator_current_action(self) -> Action | None:
        if not self._orchestrator:
            return
        return self._orchestrator.current_action

    def delete_hook(self, agent_id: str) -> bool:
        subagent = self._subagents.get(agent_id)
        if subagent is None or subagent.hook is None:
            return False
        subagent.hook.stop()
        subagent.hook = None
        subagent.cron = None
        subagent.time = None
        return True

    def delete_subagent(self, agent_id: str) -> bool:
        subagent = self._subagents.pop(agent_id, None)
        if subagent is None:
            return False

        if subagent.hook:
            subagent.hook.stop()
        subagent.agent.stop()
        self._status_publisher.notify()
        return True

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
