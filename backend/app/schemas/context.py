from typing import Literal
from pydantic import BaseModel, Field

DeviceType = Literal["desktop", "mobile"]
UrgencyLevel = Literal["low", "normal", "high"]


class ContextState(BaseModel):
    device: DeviceType = "desktop"
    urgency: UrgencyLevel = "normal"
    accessibility: bool = False


class MorphRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=300, description="User natural-language task objective")
    context: ContextState = Field(default_factory=ContextState)