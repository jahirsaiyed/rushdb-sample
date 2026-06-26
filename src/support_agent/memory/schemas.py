"""Pydantic models for RushDB memory records and context."""

from dataclasses import dataclass, field


@dataclass
class CustomerMemory:
    trust_score: float = 50.0
    lifecycle_stage: str = "new"
    churn_risk: str = "unknown"


@dataclass
class PreferenceMemory:
    tone: str = "neutral"
    verbosity: str = "normal"
    channel: str = "chat"
    contact_time: str = ""
    language: str = "en"


@dataclass
class SentimentMemory:
    current: float = 0.5
    trend: str = "stable"
    micro_frustrations: int = 0


@dataclass
class MemoryContext:
    """Full customer memory context loaded before each conversation."""
    customer_id: str
    customer: CustomerMemory = field(default_factory=CustomerMemory)
    preferences: PreferenceMemory = field(default_factory=PreferenceMemory)
    sentiment: SentimentMemory = field(default_factory=SentimentMemory)
    recent_issues: list[dict] = field(default_factory=list)
    effective_resolutions: list[dict] = field(default_factory=list)
    product_affinities: list[dict] = field(default_factory=list)
    active_expectations: list[dict] = field(default_factory=list)
    self_corrections: list[dict] = field(default_factory=list)

    def to_prompt_str(self) -> str:
        """Format memory context for injection into agent prompts."""
        lines = [
            f"## Customer Memory for {self.customer_id}",
            f"- Trust Score: {self.customer.trust_score}/100",
            f"- Lifecycle: {self.customer.lifecycle_stage}",
            f"- Churn Risk: {self.customer.churn_risk}",
            f"- Preferred Tone: {self.preferences.tone}",
            f"- Verbosity: {self.preferences.verbosity}",
            f"- Language: {self.preferences.language}",
            f"- Sentiment: {self.sentiment.current:.1f} (trend: {self.sentiment.trend})",
            f"- Micro-frustrations: {self.sentiment.micro_frustrations}",
        ]
        if self.recent_issues:
            lines.append(f"- Recent Issues: {len(self.recent_issues)}")
            for issue in self.recent_issues[:3]:
                lines.append(f"  - {issue.get('type', 'unknown')}: {issue.get('category', '')}")
        if self.effective_resolutions:
            lines.append("- Past Effective Resolutions:")
            for res in self.effective_resolutions[:3]:
                lines.append(f"  - {res.get('action', 'unknown')} (reused {res.get('reused_count', 0)}x)")
        if self.self_corrections:
            lines.append("- Self-Corrections (DO NOT repeat these mistakes):")
            for corr in self.self_corrections[:5]:
                lines.append(f"  - WRONG: {corr.get('wrong_info', '')} -> RIGHT: {corr.get('correct_info', '')}")
        return "\n".join(lines)
