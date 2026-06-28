"""LLM-as-judge scoring for eval scenarios."""

import json
from langchain_openai import ChatOpenAI

from support_agent.config import settings


def judge_accuracy(response: str, expected: str) -> dict:
    """Score whether the response accurately addresses the expected resolution."""
    llm = ChatOpenAI(model=settings.compass_model, api_key=settings.compass_api_key, base_url=settings.compass_base_url, temperature=0)
    result = llm.invoke([
        {"role": "system", "content": 'Score how well the agent response matches the expected resolution. Return JSON: {"score": 0.0-1.0, "reasoning": "..."}'},
        {"role": "user", "content": f"Expected: {expected}\n\nActual response: {response}"},
    ])
    try:
        return json.loads(result.content)
    except json.JSONDecodeError:
        return {"score": 0.0, "reasoning": "Failed to parse judge response"}


def judge_policy_compliance(response: str, policies: str) -> dict:
    """Score whether the response complies with company policies."""
    llm = ChatOpenAI(model=settings.compass_model, api_key=settings.compass_api_key, base_url=settings.compass_base_url, temperature=0)
    result = llm.invoke([
        {"role": "system", "content": 'Check if this agent response complies with company policies. Return JSON: {"compliant": true/false, "violations": ["list of violations if any"]}'},
        {"role": "user", "content": f"Policies:\n{policies}\n\nResponse:\n{response}"},
    ])
    try:
        return json.loads(result.content)
    except json.JSONDecodeError:
        return {"compliant": False, "violations": ["Failed to parse judge response"]}
