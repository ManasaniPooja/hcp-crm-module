import enum
import uuid
from datetime import datetime

from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship

from .database import Base


def gen_uuid() -> str:
    return str(uuid.uuid4())


class InteractionType(str, enum.Enum):
    in_person = "in_person"
    video_call = "video_call"
    phone_call = "phone_call"
    email = "email"
    conference = "conference"


class SentimentType(str, enum.Enum):
    positive = "positive"
    neutral = "neutral"
    negative = "negative"


class HCP(Base):
    """Healthcare Professional"""
    __tablename__ = "hcps"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    name = Column(String(255), nullable=False)
    specialty = Column(String(255))
    institution = Column(String(255))
    email = Column(String(255))
    phone = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)

    interactions = relationship(
        "Interaction", back_populates="hcp", cascade="all, delete-orphan"
    )


class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    hcp_id = Column(String(36), ForeignKey("hcps.id"), nullable=False)
    rep_name = Column(String(255), default="Field Rep")
    interaction_type = Column(Enum(InteractionType), default=InteractionType.in_person)
    interaction_date = Column(DateTime, default=datetime.utcnow)

    raw_notes = Column(Text)          # original free text / chat transcript
    summary = Column(Text)            # LLM-generated summary
    attendees = Column(Text)          # comma-separated names present at the interaction
    topics_discussed = Column(Text)   # comma-separated
    products_discussed = Column(Text)  # comma-separated
    materials_shared = Column(Text)   # e.g. brochures, leave-behinds (distinct from drug samples)
    samples_provided = Column(Text)
    outcomes = Column(Text)           # key outcomes / agreements reached
    follow_up_actions = Column(Text)
    sentiment = Column(Enum(SentimentType), default=SentimentType.neutral)
    compliance_flag = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    hcp = relationship("HCP", back_populates="interactions")
