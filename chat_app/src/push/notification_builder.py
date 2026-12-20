import re

from shared_models.chat_elements import Message, MessageReaction

AGENT_NAME = "Luna"
PREVIEW_LENGTH = 100
ICON = "/static/icons/icon-192.png"

EMOJIS = {
    "thumbs_up": "👍",
    "thumbs_down": "👎",
    "heart": "❤️",
    "laugh": "😂",
    "surprised": "😮",
    "sad": "😢",
    "party": "🎉",
    "fire": "🔥",
    "eyes": "👀",
    "pray": "🙏",
    "check": "✅",
    "thinking": "🤔",
}

TEXTS = {
    "de": {"attachment": "📎 Anhang", "reaction": "reagierte mit {emoji}"},
    "en": {"attachment": "📎 Attachment", "reaction": "reacted with {emoji}"},
}

LINK = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")
MARKUP = re.compile(r"[`*_#>~|]+")
WHITESPACE = re.compile(r"\s+")


class NotificationBuilder:
    def __init__(self, language: str) -> None:
        self._texts = TEXTS[language]

    def build(self, element: Message | MessageReaction) -> dict[str, str]:
        body = self._message_body(element) if isinstance(element, Message) else self._reaction_body(element)
        tag = element.id if isinstance(element, Message) else f"reaction-{element.message_id}-{element.emoji}"
        return {"title": AGENT_NAME, "body": body, "tag": tag, "icon": ICON, "badge": ICON}

    def _message_body(self, message: Message) -> str:
        preview = self._preview(message.content)
        return preview or self._texts["attachment"]

    def _reaction_body(self, reaction: MessageReaction) -> str:
        return self._texts["reaction"].format(emoji=EMOJIS[reaction.emoji])

    @staticmethod
    def _preview(content: str) -> str:
        plain = MARKUP.sub("", LINK.sub(r"\1", content))
        collapsed = WHITESPACE.sub(" ", plain).strip()
        if len(collapsed) <= PREVIEW_LENGTH:
            return collapsed
        return collapsed[: PREVIEW_LENGTH - 1].rstrip() + "…"
