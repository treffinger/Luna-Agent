from context_renderer import ContextRenderer
from logger import logger
from models import SystemMessage, UserMessage

from .context_history import ContextHistory
from .language_model import LanguageModel


class ContextCompressor:
    def __init__(self, language_model: LanguageModel, prompt: str, threshold: int) -> None:
        self._language_model = language_model
        self._prompt = prompt
        self._threshold = threshold

    def compress_if_needed(self, history: ContextHistory, agent_id: str) -> None:
        if history.context_tokens >= self._threshold:
            self.compress(history, agent_id)

    def compress(self, history: ContextHistory, agent_id: str) -> None:
        to_summarize, _ = history.split_open_messages()
        if not to_summarize:
            return

        logger.info(f'Compressing the context of agent "{agent_id}" ({history.context_tokens} tokens).')
        try:
            completion = self._language_model.complete(
                [
                    SystemMessage(content=self._prompt).model_dump(),
                    UserMessage(content=ContextRenderer.render_transcript(to_summarize)).model_dump(),
                ]
            )
        except Exception as e:
            logger.error(f'Could not compress the context of agent "{agent_id}".', exc_info=e)
            return

        summary = completion.message.content
        if not summary or not summary.strip():
            logger.error(f'Could not compress the context of agent "{agent_id}": the summary is empty.')
            return

        history.replace_with_summary(UserMessage(content=ContextRenderer.render_compression_summary(summary.strip())))
