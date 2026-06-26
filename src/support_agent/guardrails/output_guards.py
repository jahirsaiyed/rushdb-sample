"""Output guardrails — run after the agent generates a response."""

import re
from dataclasses import dataclass

import structlog

from support_agent.guardrails.agent_limits import DEFAULT_GUARDRAILS

logger = structlog.get_logger()


@dataclass
class OutputGuardResult:
    passed: bool
    response: str
    guard_triggered: str = ""
    rewrite_reason: str = ""


def check_commitment_guard(response: str, customer_tier: str) -> OutputGuardResult:
    """Check if the agent is making commitments beyond its authority."""
    max_discount = DEFAULT_GUARDRAILS.max_discount_percent.get(customer_tier, 10)

    # Look for discount promises
    discount_pattern = re.compile(r"(\d+)%\s*(?:discount|off|reduction)", re.IGNORECASE)
    matches = discount_pattern.findall(response)
    for match in matches:
        offered = int(match)
        if offered > max_discount:
            logger.warning("commitment_guard_triggered", offered=offered, max=max_discount, tier=customer_tier)
            return OutputGuardResult(
                passed=False, response=response,
                guard_triggered="commitment_guard",
                rewrite_reason=f"Offered {offered}% discount exceeds {max_discount}% limit for {customer_tier} tier",
            )

    # Look for refund promises
    refund_pattern = re.compile(r"\$(\d+(?:\.\d{2})?)\s*(?:refund|credit|back)", re.IGNORECASE)
    matches = refund_pattern.findall(response)
    for match in matches:
        amount = float(match)
        if amount > DEFAULT_GUARDRAILS.max_refund_without_approval:
            logger.warning("refund_guard_triggered", amount=amount, max=DEFAULT_GUARDRAILS.max_refund_without_approval)
            return OutputGuardResult(
                passed=False, response=response,
                guard_triggered="commitment_guard",
                rewrite_reason=f"Refund ${amount} exceeds ${DEFAULT_GUARDRAILS.max_refund_without_approval} limit",
            )

    return OutputGuardResult(passed=True, response=response)


def check_pii_leak(response: str) -> OutputGuardResult:
    """Ensure the response doesn't leak other customers' data."""
    # Check for patterns that might indicate cross-customer data
    ssn_pattern = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
    cc_pattern = re.compile(r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b")

    if ssn_pattern.search(response) or cc_pattern.search(response):
        logger.error("pii_leak_detected_in_response")
        return OutputGuardResult(
            passed=False, response=response,
            guard_triggered="pii_leak",
            rewrite_reason="Response contains PII that must be removed",
        )

    return OutputGuardResult(passed=True, response=response)


def run_output_guards(response: str, customer_tier: str = "standard") -> OutputGuardResult:
    """Run all output guardrails on an agent response."""
    # 1. PII leak check
    pii_result = check_pii_leak(response)
    if not pii_result.passed:
        return pii_result

    # 2. Commitment guard
    commitment_result = check_commitment_guard(response, customer_tier)
    if not commitment_result.passed:
        return commitment_result

    return OutputGuardResult(passed=True, response=response)
