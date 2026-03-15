from datetime import date as dt_date
from datetime import datetime
from datetime import time as dt_time
from typing import Any, Literal

from pydantic import BaseModel, Field


SentimentValue = Literal["Positive", "Neutral", "Negative"]


class HCPBase(BaseModel):
    name: str
    specialty: str | None = None
    hospital: str | None = None


class HCPRead(HCPBase):
    id: int

    model_config = {"from_attributes": True}


class InteractionCreate(BaseModel):
    hcp_name: str
    interaction_type: str
    date: dt_date
    time: dt_time
    topics_discussed: list[str] | str = Field(default_factory=list)
    materials_shared: list[str] | str = Field(default_factory=list)
    samples_distributed: int = 0
    sentiment: SentimentValue = "Neutral"
    outcomes: str | None = None
    follow_up_actions: str | None = None
    notes: str | None = None


class InteractionUpdate(BaseModel):
    interaction_id: int
    hcp_name: str | None = None
    interaction_type: str | None = None
    date: dt_date | None = None
    time: dt_time | None = None
    topics_discussed: list[str] | str | None = None
    materials_shared: list[str] | str | None = None
    samples_distributed: int | None = None
    sentiment: SentimentValue | None = None
    outcomes: str | None = None
    follow_up_actions: str | None = None
    notes: str | None = None


class InteractionRead(BaseModel):
    id: int
    hcp_id: int
    hcp_name: str
    interaction_type: str
    topics_discussed: list[str]
    materials_shared: list[str]
    samples_distributed: int
    sentiment: SentimentValue
    outcomes: str | None = None
    follow_up_actions: str | None = None
    notes: str | None = None
    timestamp: datetime


class AgentChatRequest(BaseModel):
    message: str


class AgentChatResponse(BaseModel):
    reply: str
    tool_used: str
    structured_data: dict[str, Any] | None = None
    interaction: InteractionRead | None = None
