from typing import Annotated

from pydantic import Field, TypeAdapter

from shared_models.chat_elements import ChoiceAnswer, Message, MessageReaction, ReadReceipt

LOGGED_TYPES = (Message, MessageReaction, ReadReceipt, ChoiceAnswer)
LoggedElement = Annotated[Message | MessageReaction | ReadReceipt | ChoiceAnswer, Field(discriminator="type")]
LOGGED_ELEMENT_ADAPTER = TypeAdapter(LoggedElement)
