import logging

import litellm
from litellm import CustomStreamWrapper, ModelResponse, completion, stream_chunk_builder
from litellm.exceptions import (
    APIConnectionError,
    BadGatewayError,
    InternalServerError,
    RateLimitError,
    ServiceUnavailableError,
    Timeout,
)
from tenacity import before_sleep_log, retry, retry_if_exception_type, stop_after_attempt, wait_random_exponential

from logger import logger
from models import AgentMessage
from models.language_model import Completion
from shared_models.config import AgentConfig

TRANSIENT_ERRORS = (
    APIConnectionError,
    BadGatewayError,
    InternalServerError,
    RateLimitError,
    ServiceUnavailableError,
    Timeout,
)

litellm.suppress_debug_info = True


class LanguageModel:
    def __init__(self, config: AgentConfig) -> None:
        self._config = config

    @retry(
        retry=retry_if_exception_type(TRANSIENT_ERRORS),
        wait=wait_random_exponential(multiplier=2, max=10),
        stop=stop_after_attempt(50),
        before_sleep=before_sleep_log(logger, logging.WARNING),
        reraise=True,
    )
    def complete(self, messages: list[dict], tools: list[dict] | None = None) -> Completion:
        stream = completion(
            model=self._config.model,
            messages=messages,
            tools=tools,
            reasoning_effort=self._config.reasoning_effort,
            allowed_openai_params=["reasoning_effort"],
            tool_choice="auto" if tools else None,
            stream=True,
            stream_options={"include_usage": True},
            timeout=60,
            api_key=self._config.llm_api_key.get_secret_value(),
            api_base=self._config.endpoint,
        )

        if not isinstance(stream, CustomStreamWrapper):
            raise ValueError

        response = stream_chunk_builder(list(stream))
        if not isinstance(response, ModelResponse):
            raise ValueError

        response_message = response.choices[0].message
        usage = getattr(response, "usage", None)
        return Completion(
            message=AgentMessage(
                content=response_message.content,
                tool_calls=response_message.tool_calls or [],
                reasoning_content=getattr(response_message, "reasoning_content", None),
            ),
            context_tokens=usage.total_tokens if usage else 0,
        )
