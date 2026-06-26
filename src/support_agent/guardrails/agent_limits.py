"""Agent-level guardrail configuration."""

from dataclasses import dataclass, field


@dataclass
class AgentGuardrails:
    max_discount_percent: dict = field(default_factory=lambda: {
        "standard": 10,
        "premium": 15,
        "vip": 25,
    })
    max_refund_without_approval: float = 100.00
    max_turns_before_escalation: int = 10
    forbidden_actions: list[str] = field(default_factory=lambda: [
        "delete_customer_account",
        "modify_payment_method",
        "access_other_customer_data",
    ])
    require_human_approval: list[str] = field(default_factory=lambda: [
        "refund_above_threshold",
        "override_return_window",
        "apply_lifetime_discount",
    ])


DEFAULT_GUARDRAILS = AgentGuardrails()
