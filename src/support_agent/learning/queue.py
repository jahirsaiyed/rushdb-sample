"""Event queue for conversation events. Uses Redis when available, in-memory fallback."""

import json
from collections import deque
from dataclasses import asdict

import structlog

from support_agent.config import get_settings
from support_agent.learning.event import ConversationEvent

logger = structlog.get_logger()


class EventQueue:
    """Event queue backed by Redis or in-memory deque."""

    def __init__(self):
        self._redis = None
        self._fallback: deque[dict] = deque(maxlen=10000)
        self._queue_key = "support:learning:events"

    def _get_redis(self):
        if self._redis is None:
            try:
                import redis
                self._redis = redis.from_url(get_settings().redis_url)
                self._redis.ping()
            except Exception as e:
                logger.warning("redis_unavailable_using_memory", error=str(e))
                self._redis = False
        return self._redis if self._redis else None

    def push(self, event: ConversationEvent) -> None:
        data = asdict(event)
        data["timestamp"] = event.timestamp.isoformat()
        r = self._get_redis()
        if r:
            r.rpush(self._queue_key, json.dumps(data))
        else:
            self._fallback.append(data)

    def pop(self) -> dict | None:
        r = self._get_redis()
        if r:
            raw = r.lpop(self._queue_key)
            return json.loads(raw) if raw else None
        return self._fallback.popleft() if self._fallback else None

    def size(self) -> int:
        r = self._get_redis()
        if r:
            return r.llen(self._queue_key)
        return len(self._fallback)
