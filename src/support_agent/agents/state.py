"""Shared state types for the agent system."""

from typing import Annotated, TypedDict

from langgraph.graph.message import add_messages


class SupervisorState(TypedDict):
    messages: Annotated[list, add_messages]
    customer_id: str
    memory_context: dict
    intent: str
    routed_to: str
    resolution: dict
    conversation_id: str
    channel: str
