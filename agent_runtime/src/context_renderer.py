from xml.sax.saxutils import escape

from clock import Clock
from models import Skill, TriggerEvent
from models.memory import MemoryFile
from shared_models.chat_elements import Message

ATTACHMENT_DIR = "/mnt/attachments"


class ContextRenderer:
    @staticmethod
    def render_user_message(message: Message | TriggerEvent) -> str:
        if isinstance(message, TriggerEvent):
            return f"<event>\n<type>{message.type}</type>\n<timestamp>{message.timestamp}</timestamp>\n</event>"

        else:
            files = "".join(
                f"<attachment>{ATTACHMENT_DIR}/{file.id}/{file.name}</attachment>\n" for file in message.attachments
            )
            attachments = f"<attachments>\n{files}</attachments>\n" if files else ""
            return f"<message-info>\n<sender-id>{message.sender_id}</sender-id>\n<message-id>{message.id}</message-id>\n<sent-at>{message.timestamp}</sent-at>\n<read-at>{Clock.now()}</read-at>\n{attachments}</message-info>\n{message.content}"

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
