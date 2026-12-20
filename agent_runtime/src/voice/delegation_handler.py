import json
import time
from threading import Lock

from litellm import ModelResponse, completion
from litellm.types.utils import ChatCompletionMessageToolCall

from logger import logger
from tools.tool import Tool
from voice.live_session import LiveSession
from voice.tools.end_call import EndCall
from voice.transcript import Transcript

TRANSCRIPT_DELAY_SECONDS = 0.5
TIMEOUT_SECONDS = 20


class DelegationHandler:
    def __init__(
        self,
        model: str,
        api_key: str,
        prompt: str,
        transcript: Transcript,
        live_session: LiveSession,
        tools: list[Tool],
    ) -> None:
        self._model = model
        self._api_key = api_key
        self._prompt = prompt
        self._transcript = transcript
        self._live_session = live_session
        self._tools = tools
        self._lock = Lock()

    def handle(self, delegation_id: str) -> None:
        with self._lock:
            try:
                self._answer(delegation_id)
            except Exception as e:
                logger.error("Could not handle a delegation of the voice agent.", exc_info=e)
                self._live_session.append_commentary("This could not be processed.", delegation_id)

    def _answer(self, delegation_id: str) -> None:
        time.sleep(TRANSCRIPT_DELAY_SECONDS)
        response = completion(
            model=self._model,
            messages=[
                {"role": "system", "content": self._prompt},
                {"role": "user", "content": f"<transcript>\n{self._transcript.render()}\n</transcript>"},
            ],
            tools=[tool.schema for tool in self._tools],
            tool_choice="auto",
            timeout=TIMEOUT_SECONDS,
            num_retries=1,
            api_key=self._api_key,
        )
        if not isinstance(response, ModelResponse):
            raise ValueError

        message = response.choices[0].message
        for call in message.tool_calls or []:
            if not isinstance(call, ChatCompletionMessageToolCall):
                continue

            tool = next((tool for tool in self._tools if tool.name == call.function.name), None)
            result = (
                tool.run(call.function.arguments)
                if tool
                else json.dumps({"error": f"Unknown tool: {call.function.name}"})
            )
            logger.info(f'Voice agent has triggered "{call.function.name}" with: {call.function.arguments}')
            if not isinstance(result, str):
                raise ValueError("Tools of the voice agent must return text.")
            is_hanging_up = isinstance(tool, EndCall) and "error" not in json.loads(result)
            if not is_hanging_up:
                self._live_session.append_thinking(result, delegation_id)

        if message.content and not message.tool_calls:
            logger.info(f"Delegation answered without a tool: {message.content}")
            self._live_session.append_commentary(message.content, delegation_id)
