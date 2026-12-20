from typing import Annotated

from pydantic import Field, TypeAdapter

from shared_models.chat_elements import Message, MessageReaction, ReadReceipt

LOGGED_TYPES = (Message, MessageReaction, ReadReceipt)
LoggedElement = Annotated[Message | MessageReaction | ReadReceipt, Field(discriminator="type")]
LOGGED_ELEMENT_ADAPTER = TypeAdapter(LoggedElement)
