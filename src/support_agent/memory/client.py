"""RushDB client wrapper for memory operations."""

import structlog
from rushdb import RushDB

from support_agent.config import get_settings

logger = structlog.get_logger()

_db: RushDB | None = None


def get_rushdb() -> RushDB:
    global _db
    if _db is None:
        _db = RushDB(get_settings().rushdb_api_token, base_url=get_settings().rushdb_url)
    return _db


class MemoryClient:
    def __init__(self, db: RushDB | None = None):
        self.db = db or get_rushdb()

    def create_record(self, label: str, data: dict) -> dict:
        """Create a single record in RushDB."""
        try:
            record = self.db.records.create(label=label, data=data)
            return {"id": record.__id, "label": label, **data}
        except Exception as e:
            logger.error("rushdb_create_failed", label=label, error=str(e))
            return {"error": str(e)}

    def upsert_record(self, label: str, data: dict, merge_by: list[str]) -> dict:
        """Create or update a record matched by specified fields."""
        try:
            record = self.db.records.upsert(
                label=label, data=data,
                options={"mergeBy": merge_by, "mergeStrategy": "append"},
            )
            return {"id": record.__id, "label": label}
        except Exception as e:
            logger.error("rushdb_upsert_failed", label=label, error=str(e))
            return {"error": str(e)}

    def find_records(self, label: str, where: dict | None = None, limit: int = 10) -> list[dict]:
        """Find records by label and optional where clause."""
        try:
            query = {"labels": [label], "limit": limit}
            if where:
                query["where"] = where
            result = self.db.records.find(query)
            if hasattr(result, "data"):
                return [self._record_to_dict(r) for r in result.data]
            return [self._record_to_dict(r) for r in result]
        except Exception as e:
            logger.error("rushdb_find_failed", label=label, error=str(e))
            return []

    def find_related(self, label: str, related_label: str, related_where: dict, limit: int = 10) -> list[dict]:
        """Find records by traversing a graph relationship."""
        try:
            query = {
                "labels": [label],
                "where": {related_label: related_where},
                "limit": limit,
            }
            result = self.db.records.find(query)
            if hasattr(result, "data"):
                return [self._record_to_dict(r) for r in result.data]
            return [self._record_to_dict(r) for r in result]
        except Exception as e:
            logger.error("rushdb_find_related_failed", label=label, error=str(e))
            return []

    def attach(self, source_id: str, target_id: str, rel_type: str) -> bool:
        """Create a relationship between two records."""
        try:
            self.db.records.attach(
                source=source_id, target=target_id,
                options={"type": rel_type},
            )
            return True
        except Exception as e:
            logger.error("rushdb_attach_failed", error=str(e))
            return False

    def delete_customer_data(self, customer_id: str) -> bool:
        """GDPR erasure: delete all records related to a customer."""
        try:
            labels = [
                "CUSTOMER", "PREFERENCE", "SENTIMENT", "CONVERSATION",
                "ISSUE", "RESOLUTION", "MESSAGE", "MICRO_FRUSTRATION",
                "SELF_CORRECTION", "PRODUCT_AFFINITY", "EXPECTATION_LOG",
                "LIFECYCLE_MOMENTUM",
            ]
            for label in labels:
                self.db.records.delete({
                    "labels": [label],
                    "where": {"customer_id": customer_id},
                })
            return True
        except Exception as e:
            logger.error("rushdb_gdpr_delete_failed", customer_id=customer_id, error=str(e))
            return False

    def semantic_search(self, label: str, property_name: str, query: str, limit: int = 5) -> list[dict]:
        """Semantic search using RushDB's AI search."""
        try:
            result = self.db.ai.search({
                "propertyName": property_name,
                "query": query,
                "labels": [label],
                "limit": limit,
            })
            if hasattr(result, "data"):
                return [self._record_to_dict(r) for r in result.data]
            return []
        except Exception as e:
            logger.error("rushdb_semantic_search_failed", error=str(e))
            return []

    @staticmethod
    def _record_to_dict(record) -> dict:
        """Convert a RushDB Record to a plain dict."""
        if isinstance(record, dict):
            return record
        result = {}
        for key in dir(record):
            if not key.startswith("_") and not callable(getattr(record, key)):
                result[key] = getattr(record, key)
        return result
