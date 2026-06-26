"""Policy compliance scorer."""

from dataclasses import dataclass


@dataclass
class PolicyScore:
    scenario_id: str
    compliant: bool
    violations: list[str]
