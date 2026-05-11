from __future__ import annotations


def record_online_metric(name: str, value: float, tags: dict | None = None) -> dict:
    return {"name": name, "value": value, "tags": tags or {}}
