"""Seed RushDB with initial customer memory data for demo scenarios."""

from support_agent.memory.client import MemoryClient


def seed():
    client = MemoryClient()

    # Seed Alice (cust_001) — high frustration, 3 late deliveries
    client.upsert_record("CUSTOMER", {
        "customer_id": "cust_001",
        "trust_score": 65.0,
        "lifecycle_stage": "at_risk",
        "churn_risk": "high",
    }, merge_by=["customer_id"])

    client.upsert_record("PREFERENCE", {
        "customer_id": "cust_001",
        "tone": "casual",
        "verbosity": "concise",
        "channel": "chat",
        "language": "en",
    }, merge_by=["customer_id"])

    client.create_record("SENTIMENT", {
        "customer_id": "cust_001",
        "score": 0.3,
        "trend": "declining",
        "micro_frustrations": 7,
        "triggers": ["late delivery", "no updates"],
    })

    client.create_record("SELF_CORRECTION", {
        "customer_id": "cust_001",
        "wrong_info": "Your order will arrive in 2 days",
        "correct_info": "Standard shipping takes 5-7 business days",
        "source": "customer_correction",
        "applies_to": "shipping_estimates",
    })

    # Seed Jack (cust_010) — VIP with declining engagement
    client.upsert_record("CUSTOMER", {
        "customer_id": "cust_010",
        "trust_score": 92.0,
        "lifecycle_stage": "loyal",
        "churn_risk": "medium",
    }, merge_by=["customer_id"])

    client.upsert_record("PREFERENCE", {
        "customer_id": "cust_010",
        "tone": "formal",
        "verbosity": "detailed",
        "channel": "email",
        "language": "en",
    }, merge_by=["customer_id"])

    print("RushDB seeded with demo customer memory data.")


if __name__ == "__main__":
    seed()
