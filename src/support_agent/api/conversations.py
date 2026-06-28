"""Conversation REST endpoints."""

from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from langchain_core.messages import HumanMessage

from support_agent.api import conversation_store as store
from support_agent.api.auth import verify_token
from support_agent.api.schemas import (
    ConversationHistory,
    FeedbackRequest,
    SendMessageRequest,
    SendMessageResponse,
    StartConversationRequest,
    StartConversationResponse,
)

router = APIRouter(prefix="/api/v1/conversations", tags=["conversations"])


def _get_supervisor():
    from support_agent.agents.supervisor import build_supervisor_graph
    return build_supervisor_graph()


@router.post("/", response_model=StartConversationResponse)
def start_conversation(body: StartConversationRequest, auth: dict = Depends(verify_token)):
    conv_id = uuid4().hex[:16]
    store.create_conversation(conv_id, body.customer_id, body.channel)
    return StartConversationResponse(
        conversation_id=conv_id,
        customer_id=body.customer_id,
        channel=body.channel,
    )


@router.get("/", response_model=list[ConversationHistory])
def list_conversations(customer_id: str | None = None, auth: dict = Depends(verify_token)):
    rows = store.list_conversations(customer_id)
    return [
        ConversationHistory(
            conversation_id=r["conversation_id"],
            customer_id=r["customer_id"],
            messages=r.get("messages", []),
        )
        for r in rows
    ]


@router.post("/{conv_id}/messages", response_model=SendMessageResponse)
def send_message(conv_id: str, body: SendMessageRequest, auth: dict = Depends(verify_token)):
    session = store.get_conversation(conv_id)
    if not session:
        raise HTTPException(404, "Conversation not found")
    if not session.get("active", True):
        raise HTTPException(400, "Conversation is closed")

    store.append_message(conv_id, "user", body.content)

    graph = _get_supervisor()
    result = graph.invoke({
        "messages": [HumanMessage(content=body.content)],
        "customer_id": session["customer_id"],
        "memory_context": {},
        "intent": "",
        "routed_to": "",
        "resolution": {},
        "conversation_id": conv_id,
        "channel": session["channel"],
    })

    ai_messages = [m for m in result.get("messages", []) if hasattr(m, "type") and m.type == "ai"]
    response_text = ai_messages[-1].content if ai_messages else "I'm sorry, I couldn't process that."

    store.append_message(conv_id, "assistant", response_text)
    msg_id = uuid4().hex[:16]

    return SendMessageResponse(
        message_id=msg_id,
        content=response_text,
        agent=result.get("routed_to", "supervisor"),
        metadata={"intent": result.get("intent", "")},
    )


@router.get("/{conv_id}", response_model=ConversationHistory)
def get_conversation(conv_id: str, auth: dict = Depends(verify_token)):
    session = store.get_conversation(conv_id)
    if not session:
        raise HTTPException(404, "Conversation not found")
    return ConversationHistory(
        conversation_id=conv_id,
        customer_id=session["customer_id"],
        messages=session.get("messages", []),
    )


@router.post("/{conv_id}/feedback")
def submit_feedback(conv_id: str, body: FeedbackRequest, auth: dict = Depends(verify_token)):
    session = store.get_conversation(conv_id)
    if not session:
        raise HTTPException(404, "Conversation not found")
    store.set_feedback(conv_id, body.score, body.comment)
    return {"ok": True, "conversation_id": conv_id}
