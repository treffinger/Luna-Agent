from xml.sax.saxutils import escape

from litellm.types.utils import ChatCompletionMessageToolCall
from pydantic import BaseModel

from clock import Clock
from models import AgentMessage, Skill, TextContent, ToolResult, UserMessage
from models.events import Heartbeat, Restart, SubagentSummary, TriggerEvent
from models.history import HistoryMessage
from models.memory import MemoryFile
from shared_models.chat_elements import ChatElement, ChoiceAnswer, Message

ATTACHMENT_DIR = "/mnt/attachments"
MAX_TOOL_RESULT_CHARS = 20_000


class ContextRenderer:
    @staticmethod
    def render_user_message(message: ChatElement | TriggerEvent) -> str:
        if isinstance(message, Heartbeat):
            subagents = "".join(ContextRenderer._render_subagent_summary(subagent) for subagent in message.subagents)
            servers = "".join(f"<server>{escape(name)}</server>\n" for name in message.connected_mcp_servers)
            return (
                "<event>\n"
                "<type>heartbeat</type>\n"
                f"<timestamp>{message.timestamp}</timestamp>\n"
                f"<subagents>\n{subagents}</subagents>\n"
                f"<connected-mcp-servers>\n{servers}</connected-mcp-servers>\n"
                f"<instructions>\n{message.instructions}\n</instructions>\n"
                "</event>"
            )
        elif isinstance(message, Restart):
            return (
                "<event>\n"
                "<type>restart</type>\n"
                f"<timestamp>{message.timestamp}</timestamp>\n"
                f"<instructions>\n{message.instructions}\n</instructions>\n"
                "</event>"
            )
        elif isinstance(message, TriggerEvent):
            return ContextRenderer.render_shortened_event(message)
        elif isinstance(message, ChoiceAnswer):
            options = "".join(f"<option>{option}</option>\n" for option in message.selected)
            return (
                "<choice-answer>\n"
                f"<sender-id>{message.sender_id}</sender-id>\n"
                f"<message-id>{message.message_id}</message-id>\n"
                f"<answered-at>{message.timestamp}</answered-at>\n"
                f"<read-at>{Clock.now()}</read-at>\n"
                f"<selected-options>\n{options}</selected-options>\n"
                "</choice-answer>"
            )
        elif isinstance(message, Message):
            files = "".join(
                f"<attachment>{ATTACHMENT_DIR}/{file.id}/{file.name}</attachment>\n" for file in message.attachments
            )
            attachments = f"<attachments>\n{files}</attachments>\n" if files else ""
            return (
                "<message-info>\n"
                f"<sender-id>{message.sender_id}</sender-id>\n"
                f"<message-id>{message.id}</message-id>\n"
                f"<sent-at>{message.timestamp}</sent-at>\n"
                f"<read-at>{Clock.now()}</read-at>\n"
                f"{attachments}</message-info>\n"
                f"{message.content}"
            )

        raise TypeError(f'Cannot render a chat element of type "{message.type}".')

    @staticmethod
    def render_shortened_event(event: TriggerEvent) -> str:
        # fmt: off
        return (
            "<event>\n"
            f"<type>{event.type}</type>\n"
            f"<timestamp>{event.timestamp}</timestamp>\n"
            "</event>"
        )
        # fmt: on

    @staticmethod
    def _render_subagent_summary(subagent: SubagentSummary) -> str:
        cron = f"<cron>{escape(subagent.cron)}</cron>\n" if subagent.cron else ""
        time = f"<time>{escape(subagent.time)}</time>\n" if subagent.time else ""
        return (
            "<subagent>\n"
            f"<agent-id>{subagent.agent_id}</agent-id>\n"
            f"<description>{escape(subagent.description)}</description>\n"
            f"{cron}{time}</subagent>\n"
        )

    @staticmethod
    def render_compression_summary(summary: str) -> str:
        return (
            "<context-compressed>\n"
            "<notice>Your history became too long and was replaced by the summary below. If you need an exact detail, look it up again, e.g. in the workspace or by asking the subagent involved.</notice>\n"
            f"<summary>\n{summary}\n</summary>\n"
            "</context-compressed>"
        )

    @staticmethod
    def render_transcript(messages: list[HistoryMessage]) -> str:
        entries = "".join(ContextRenderer._render_transcript_entry(message) for message in messages)
        return f"<transcript>\n{entries}</transcript>"

    @staticmethod
    def _render_transcript_entry(message: BaseModel) -> str:
        if isinstance(message, UserMessage):
            return f"<user>\n{message.content}\n</user>\n"

        if isinstance(message, AgentMessage):
            calls = "".join(
                f'<tool-call name="{call.function.name}" id="{call.id}">\n{call.function.arguments}\n</tool-call>\n'
                for call in message.tool_calls
                if isinstance(call, ChatCompletionMessageToolCall)
            )
            content = f"{message.content}\n" if message.content else ""
            return f"<assistant>\n{content}{calls}</assistant>\n"

        if isinstance(message, ToolResult):
            if isinstance(message.content, str):
                content = ContextRenderer._truncate(message.content)
            else:
                content = "\n".join(
                    ContextRenderer._truncate(part.text) if isinstance(part, TextContent) else "[image]"
                    for part in message.content
                )
            return f'<tool-result tool-call-id="{message.tool_call_id}">\n{content}\n</tool-result>\n'

        return ""

    @staticmethod
    def _truncate(text: str) -> str:
        if len(text) <= MAX_TOOL_RESULT_CHARS:
            return text
        return f"{text[:MAX_TOOL_RESULT_CHARS]}\n[... truncated]"

    @staticmethod
    def render_skills(skills: list[Skill]) -> str:
        entries = "".join(
            "<skill>\n"
            f"<name>\n{escape(skill.name)}\n</name>\n"
            f"<description>\n{escape(skill.description)}\n</description>\n"
            f"<location>\n{escape(skill.location)}\n</location>\n"
            "</skill>\n"
            for skill in skills
        )
        return f"<available-skills>\n{entries}</available-skills>"

    @staticmethod
    def render_memories(memory_files: list[MemoryFile]) -> str:
        entries = "".join(
            "<file>\n"
            f"<name>\n{escape(file.file_name)}\n</name>\n"
            f"<description>\n{escape(file.description)}\n</description>\n"
            "</file>\n"
            for file in memory_files
        )
        return f"<memory-files>\n{entries}</memory-files>"

    @staticmethod
    def render_memory_file(memory_file: MemoryFile) -> str:
        lines = [f"Memory file name: {memory_file.file_name}"]
        lines += [f"- [last change: {memory.last_change}] {memory.content}" for memory in memory_file.memories]
        return "\n".join(lines)
