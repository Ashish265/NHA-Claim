from __future__ import annotations


def decompose_reviewer_query(query: str) -> list[str]:
    parts = [part.strip() for part in query.replace("?", ".").split(".") if part.strip()]
    return parts or [query.strip()]
