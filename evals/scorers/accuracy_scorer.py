"""Accuracy scorer for eval results."""

from dataclasses import dataclass


@dataclass
class AccuracyScore:
    scenario_id: str
    accuracy: float
    tool_calls_correct: bool
    reasoning: str


def score_tool_calls(actual_calls: list[str], expected_calls: list[str]) -> bool:
    """Check if all expected tool calls were made."""
    return all(call in actual_calls for call in expected_calls)


def score_accuracy(
    scenario_id: str,
    response: str,
    expected: str,
    actual_tools: list[str],
    expected_tools: list[str],
    judge_score: float = 0.0,
) -> AccuracyScore:
    tools_correct = score_tool_calls(actual_tools, expected_tools)
    return AccuracyScore(
        scenario_id=scenario_id,
        accuracy=judge_score,
        tool_calls_correct=tools_correct,
        reasoning=f"Tool calls: {'correct' if tools_correct else 'missing some'}",
    )
