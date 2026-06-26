"""Common graph traversal queries for customer memory."""

from support_agent.memory.client import MemoryClient


def get_customer_record(client: MemoryClient, customer_id: str) -> dict | None:
    records = client.find_records("CUSTOMER", where={"customer_id": customer_id}, limit=1)
    return records[0] if records else None


def get_customer_preferences(client: MemoryClient, customer_id: str) -> dict | None:
    records = client.find_records("PREFERENCE", where={"customer_id": customer_id}, limit=1)
    return records[0] if records else None


def get_latest_sentiment(client: MemoryClient, customer_id: str) -> dict | None:
    records = client.find_records("SENTIMENT", where={"customer_id": customer_id}, limit=1)
    return records[0] if records else None


def get_recent_issues(client: MemoryClient, customer_id: str, limit: int = 5) -> list[dict]:
    return client.find_related(
        label="ISSUE",
        related_label="CONVERSATION",
        related_where={"customer_id": customer_id},
        limit=limit,
    )


def get_effective_resolutions(client: MemoryClient, customer_id: str, limit: int = 5) -> list[dict]:
    return client.find_records(
        "RESOLUTION",
        where={"customer_id": customer_id, "effective": True},
        limit=limit,
    )


def get_self_corrections(client: MemoryClient, customer_id: str, limit: int = 10) -> list[dict]:
    return client.find_records(
        "SELF_CORRECTION",
        where={"customer_id": customer_id},
        limit=limit,
    )


def get_product_affinities(client: MemoryClient, customer_id: str, limit: int = 5) -> list[dict]:
    return client.find_records(
        "PRODUCT_AFFINITY",
        where={"customer_id": customer_id},
        limit=limit,
    )


def get_active_expectations(client: MemoryClient, customer_id: str) -> list[dict]:
    return client.find_records(
        "EXPECTATION_LOG",
        where={"customer_id": customer_id, "status": "pending"},
        limit=10,
    )
