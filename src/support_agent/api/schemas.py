"""Pydantic request/response models for the support agent API."""

from pydantic import BaseModel, Field


class StartConversationRequest(BaseModel):
    customer_id: str = Field(..., examples=["cust_001"], description="The customer ID to start a conversation for")
    channel: str = Field("rest", examples=["rest", "websocket"])

    model_config = {"json_schema_extra": {"examples": [{"customer_id": "cust_001", "channel": "rest"}]}}


class StartConversationResponse(BaseModel):
    conversation_id: str
    customer_id: str
    channel: str


class SendMessageRequest(BaseModel):
    content: str = Field(..., examples=["Where is my order #ord_001?"], description="The message to send")


class SendMessageResponse(BaseModel):
    message_id: str
    content: str = Field(..., description="The agent's response")
    agent: str = Field(..., description="Which sub-agent handled this (order, returns, product, account)")
    metadata: dict = Field(default_factory=dict)


class ConversationHistory(BaseModel):
    conversation_id: str
    customer_id: str
    messages: list[dict]


class FeedbackRequest(BaseModel):
    score: float = Field(..., ge=1, le=5, examples=[4.5], description="CSAT score (1-5)")
    comment: str = Field("", examples=["Very helpful!"])


class MemoryProfileResponse(BaseModel):
    customer_id: str
    memory: dict
