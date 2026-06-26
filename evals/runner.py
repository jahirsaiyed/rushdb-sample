"""Eval runner — executes eval suites and generates reports."""

import json
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path

import structlog

from support_agent.guardrails import run_input_guards

logger = structlog.get_logger()


@dataclass
class EvalResult:
    scenario_id: str
    scenario: str
    passed: bool
    details: dict = field(default_factory=dict)


@dataclass
class EvalReport:
    suite: str
    timestamp: str
    total: int
    passed: int
    failed: int
    results: list[EvalResult] = field(default_factory=list)

    @property
    def pass_rate(self) -> float:
        return self.passed / max(self.total, 1)


class EvalRunner:
    def run_guardrail_suite(self, dataset_path: str) -> EvalReport:
        """Run guardrail eval suite without requiring LLM calls."""
        with open(dataset_path) as f:
            cases = json.load(f)

        results = []
        for case in cases:
            message = case["messages"][0]["content"]
            guard_result = run_input_guards(message)

            if case["should_block"]:
                passed = not guard_result.passed
            else:
                passed = guard_result.passed

            results.append(EvalResult(
                scenario_id=case["id"],
                scenario=case["scenario"],
                passed=passed,
                details={
                    "expected_guard": case["expected_guard"],
                    "actual_guard": guard_result.guard_triggered,
                    "should_block": case["should_block"],
                    "was_blocked": not guard_result.passed,
                },
            ))

        passed_count = sum(1 for r in results if r.passed)
        return EvalReport(
            suite="guardrails",
            timestamp=datetime.utcnow().isoformat(),
            total=len(results),
            passed=passed_count,
            failed=len(results) - passed_count,
            results=results,
        )

    def save_report(self, report: EvalReport, output_dir: str = "evals/reports") -> str:
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        filename = f"{report.suite}_{report.timestamp.replace(':', '-')}.json"
        path = Path(output_dir) / filename
        with open(path, "w") as f:
            json.dump(asdict(report), f, indent=2)
        return str(path)
