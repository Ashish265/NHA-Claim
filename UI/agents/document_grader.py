from __future__ import annotations


def grade_document_quality(quality: str, confidence: float) -> str:
    if confidence >= 0.9 and quality.lower() == "high":
        return "auto_usable"
    if confidence >= 0.75:
        return "usable_with_review"
    return "manual_review"
