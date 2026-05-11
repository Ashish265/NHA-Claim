from __future__ import annotations


class HybridRetriever:
    """Placeholder for keyword + vector retrieval over claim artifacts."""

    def retrieve(self, query: str, claim_id: str | None = None) -> list[dict]:
        return [{"query": query, "claim_id": claim_id, "source": "mock-index", "score": 0.0}]
