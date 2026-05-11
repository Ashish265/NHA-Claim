from __future__ import annotations


class SemanticCache:
    """In-memory stand-in for reusable OCR, retrieval, and adjudication artifacts."""

    def __init__(self) -> None:
        self._items: dict[str, dict] = {}

    def get(self, key: str) -> dict | None:
        return self._items.get(key)

    def set(self, key: str, value: dict) -> None:
        self._items[key] = value
