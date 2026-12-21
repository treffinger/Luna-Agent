from typing import Annotated

from pydantic import Field

type HttpUrlString = Annotated[str, Field(pattern=r"^https?://\S+$")]
