from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, ConfigDict

from .models import InteractionType, SentimentType


# ---------- HCP ----------
class HCPBase(BaseModel):
    name: str
    specialty: Optional[str] = None
    institution: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None


class HCPCreate(HCPBase):
    pass


class HCPOut(HCPBase):
    model_config = ConfigDict(from_attributes=True)
    id: str
    created_at: datetime


# ---------- Interaction ----------
class InteractionBase(BaseModel):
    hcp_id: str
    rep_name: Optional[str] = "Field Rep"
    interaction_type: InteractionType = InteractionType.in_person
    raw_notes: Optional[str] = None
    summary: Optional[str] = None
    attendees: Optional[str] = None
    topics_discussed: Optional[str] = None
    products_discussed: Optional[str] = None
    materials_shared: Optional[str] = None
    samples_provided: Optional[str] = None
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None
    sentiment: SentimentType = SentimentType.neutral
    compliance_flag: Optional[str] = None


class InteractionCreate(InteractionBase):
    """Used by the structured-form path. raw_notes is run through the
    LLM for summarization/entity-extraction server-side."""
    pass


class InteractionUpdate(BaseModel):
    rep_name: Optional[str] = None
    interaction_type: Optional[InteractionType] = None
    raw_notes: Optional[str] = None
    summary: Optional[str] = None
    attendees: Optional[str] = None
    topics_discussed: Optional[str] = None
    products_discussed: Optional[str] = None
    materials_shared: Optional[str] = None
    samples_provided: Optional[str] = None
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None
    sentiment: Optional[SentimentType] = None
    compliance_flag: Optional[str] = None


class InteractionOut(InteractionBase):
    model_config = ConfigDict(from_attributes=True)
    id: str
    interaction_date: datetime
    created_at: datetime
    updated_at: datetime


# ---------- Chat ----------
class ChatMessageIn(BaseModel):
    message: str
    session_id: str = "default"
    # optional history the frontend keeps in Redux and replays each turn
    history: Optional[List[dict]] = None


class ChatMessageOut(BaseModel):
    reply: str
    session_id: str
    tool_calls: List[dict] = []
