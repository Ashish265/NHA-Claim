from __future__ import annotations


class EvidenceReranker:
    """Reranks retrieved evidence before rule evaluation or reviewer Q&A."""

    def rerank(self, items: list[dict]) -> list[dict]:
        return sorted(items, key=lambda item: item.get("score", 0), reverse=True)
