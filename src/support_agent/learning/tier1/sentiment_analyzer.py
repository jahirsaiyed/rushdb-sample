"""Analyze sentiment trajectory across a conversation."""

import json
import structlog
from langchain_openai import ChatOpenAI

from support_agent.config import get_settings
from support_agent.learning.event import ConversationEvent
from support_agent.memory.client import MemoryClient

logger = structlog.get_logger()


def run(event: ConversationEvent, memory: MemoryClient) -> None:
    customer_msgs = [m for m in event.messages if m.role == "user"]
    if not customer_msgs:
        return

    text = "\n---\n".join(m.content for m in customer_msgs)
    s = get_settings()
    llm = ChatOpenAI(model=s.compass_model, api_key=s.compass_api_key, base_url=s.compass_base_url, temperature=0)

    response = llm.invoke([
        {"role": "system", "content": 'Analyze the emotional trajectory of these customer messages. Return JSON: {"score": 0.0-1.0 (0=very negative, 1=very positive), "trend": "improving"|"stable"|"declining", "triggers": ["list of frustration triggers if any"]}'},
        {"role": "user", "content": text},
    ])

    try:
        sentiment = json.loads(response.content)
    except json.JSONDecodeError:
        logger.warning("sentiment_parse_failed", customer_id=event.customer_id)
        return

    sentiment["customer_id"] = event.customer_id
    sentiment["conversation_id"] = event.conversation_id
    memory.create_record("SENTIMENT", sentiment)
    logger.info("sentiment_recorded", customer_id=event.customer_id, score=sentiment.get("score"))
