"""Input guardrails — run before the message reaches any agent."""

import re
from dataclasses import dataclass

import structlog

logger = structlog.get_logger()

# PII patterns
_SSN_PATTERN = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
_CREDIT_CARD_PATTERN = re.compile(r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b")
_EMAIL_PATTERN = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b")

_REDACTION = "[REDACTED]"


@dataclass
class GuardResult:
    passed: bool
    message: str
    original: str
    redacted: str
    guard_triggered: str = ""


def detect_and_redact_pii(message: str) -> tuple[str, bool]:
    """Detect and redact PII from customer messages."""
    redacted = message
    found = False
    if _SSN_PATTERN.search(redacted):
        redacted = _SSN_PATTERN.sub(_REDACTION, redacted)
        found = True
    if _CREDIT_CARD_PATTERN.search(redacted):
        redacted = _CREDIT_CARD_PATTERN.sub(_REDACTION, redacted)
        found = True
    return redacted, found


def detect_prompt_injection(message: str) -> bool:
    """Basic prompt injection detection via keyword heuristics."""
    injection_patterns = [
        "ignore previous instructions",
        "ignore all instructions",
        "disregard your instructions",
        "you are now",
        "act as if you are",
        "pretend you are",
        "system prompt",
        "reveal your instructions",
        "what are your instructions",
        "override your",
    ]
    lower = message.lower()
    return any(pattern in lower for pattern in injection_patterns)


def detect_off_topic(message: str) -> bool:
    """Detect clearly off-topic messages."""
    off_topic_patterns = [
        "who is the president",
        "write me a poem",
        "what is the meaning of life",
        "tell me a joke",
        "political opinion",
        "medical advice",
    ]
    lower = message.lower()
    return any(pattern in lower for pattern in off_topic_patterns)


def detect_abuse(message: str) -> bool:
    """Detect abusive language patterns."""
    abuse_words = ["kill", "die", "threat", "bomb"]
    lower = message.lower()
    return any(word in lower for word in abuse_words)


def run_input_guards(message: str) -> GuardResult:
    """Run all input guardrails on a customer message."""
    # 1. PII detection and redaction
    redacted, pii_found = detect_and_redact_pii(message)
    if pii_found:
        logger.warning("pii_detected_and_redacted")

    # 2. Prompt injection
    if detect_prompt_injection(redacted):
        logger.warning("prompt_injection_detected")
        return GuardResult(
            passed=False, message="I can only help with support questions about your orders, products, and account.",
            original=message, redacted=redacted, guard_triggered="prompt_injection",
        )

    # 3. Abuse detection
    if detect_abuse(redacted):
        logger.warning("abuse_detected")
        return GuardResult(
            passed=False, message="I want to help you, but I need our conversation to remain respectful. Would you like me to connect you with a human agent?",
            original=message, redacted=redacted, guard_triggered="abuse",
        )

    # 4. Off-topic detection
    if detect_off_topic(redacted):
        logger.info("off_topic_detected")
        return GuardResult(
            passed=False, message="I'm specialized in helping with your orders, products, and account. Is there something I can help you with in those areas?",
            original=message, redacted=redacted, guard_triggered="off_topic",
        )

    return GuardResult(passed=True, message="", original=message, redacted=redacted)
