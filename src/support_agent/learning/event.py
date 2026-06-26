"""Conversation event schema for the learning worker."""

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class MessageRecord:
    role: str
    content: str
    emotion: str = ""


@dataclass
class ConversationEvent:
    conversation_id: str
    customer_id: str
    channel: str
    messages: list[MessageRecord] = field(default_factory=list)
    issue_type: str | None = None
    resolution_action: str | None = None
    resolved: bool = False
    escalated: bool = False
    escalated_to: str | None = None
    duration_seconds: int = 0
    csat_score: float | None = None
    promises_made: list[dict] = field(default_factory=list)
    corrections_made: list[dict] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.utcnow)
