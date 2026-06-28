"""Build FAQ entries from successful resolutions."""

import json
import structlog
from langchain_openai import ChatOpenAI

from support_agent.config import get_settings
from support_agent.learning.event import ConversationEvent
from support_agent.memory.client import MemoryClient

logger = structlog.get_logger()


def run(event: ConversationEvent, memory: MemoryClient) -> None:
    if not event.resolved or not event.messages:
        return

    full_text = "\n".join(f"{m.role}: {m.content}" for m in event.messages)
    s = get_settings()
    llm = ChatOpenAI(model=s.compass_model, api_key=s.compass_api_key, base_url=s.compass_base_url, temperature=0)

    response = llm.invoke([
        {"role": "system", "content": 'If this conversation contains a useful product explanation or FAQ-worthy answer, extract it as JSON: {"product": "name", "question": "...", "answer": "..."}. If nothing FAQ-worthy, return {"skip": true}.'},
        {"role": "user", "content": full_text},
    ])

    try:
        result = json.loads(response.content)
    except json.JSONDecodeError:
        return

    if result.get("skip"):
        return

    memory.create_record("PRODUCT_KNOWLEDGE", {
        "product": result.get("product", ""),
        "question": result.get("question", ""),
        "answer": result.get("answer", ""),
        "source_conversation": event.conversation_id,
    })
    logger.info("product_knowledge_created", product=result.get("product"))
