from pydantic import BaseModel, Field

from .subscription_keys import SubscriptionKeys


class PushSubscription(BaseModel):
    endpoint: str = Field(pattern=r"^https://\S+$", max_length=2048)
    keys: SubscriptionKeys
