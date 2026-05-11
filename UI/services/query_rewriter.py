from __future__ import annotations


def rewrite_claim_query(query: str) -> str:
    """Normalizes reviewer questions before retrieval or routing."""
    return " ".join(query.strip().split())
