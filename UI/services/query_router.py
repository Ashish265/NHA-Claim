from __future__ import annotations


def route_query(query: str) -> str:
    lowered = query.lower()
    if "timeline" in lowered or "date" in lowered:
        return "timeline"
    if "rule" in lowered or "stg" in lowered or "policy" in lowered:
        return "rules"
    if "document" in lowered or "extra" in lowered:
        return "documents"
    return "general"
