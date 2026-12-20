from pydantic import BaseModel


class ChatElement[T: str](BaseModel):
    type: T
    recipient_id: str
    sender_id: str
