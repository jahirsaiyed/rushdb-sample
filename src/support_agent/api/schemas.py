"""Pydantic request/response models for the support agent API."""

from datetime import datetime

from pydantic import BaseModel


class StartConversationRequest(BaseModel):
    customer_id: str
    channel: str = "rest"


class StartConversationResponse(BaseModel):
    conversation_id: str
    customer_id: str
    channel: str


class SendMessageRequest(BaseModel):
    content: str


class SendMessageResponse(BaseModel):
    message_id: str
    content: str
    agent: str
    metadata: dict = {}


class ConversationHistory(BaseModel):
    conversation_id: str
    customer_id: str
    messages: list[dict]


class FeedbackRequest(BaseModel):
    score: float
    comment: str = ""


class MemoryProfileResponse(BaseModel):
    customer_id: str
    memory: dict
