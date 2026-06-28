"""Extract and update customer communication preferences from conversations."""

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

    text = "\n".join(m.content for m in customer_msgs)
    s = get_settings()
    llm = ChatOpenAI(model=s.compass_model, api_key=s.compass_api_key, base_url=s.compass_base_url, temperature=0)

    response = llm.invoke([
        {"role": "system", "content": 'Analyze this customer\'s communication style. Return JSON with keys: tone (formal/casual/neutral), verbosity (concise/normal/detailed), vocabulary (list of notable words they use for problems). Only return the JSON object.'},
        {"role": "user", "content": text},
    ])

    try:
        prefs = json.loads(response.content)
    except json.JSONDecodeError:
        logger.warning("preference_parse_failed", customer_id=event.customer_id)
        return

    prefs["customer_id"] = event.customer_id
    prefs["channel"] = event.channel
    memory.upsert_record("PREFERENCE", prefs, merge_by=["customer_id"])
    logger.info("preference_updated", customer_id=event.customer_id, tone=prefs.get("tone"))
