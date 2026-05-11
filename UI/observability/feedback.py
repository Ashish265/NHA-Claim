from __future__ import annotations


def capture_feedback(claim_id: str, rating: str, comment: str = "") -> dict:
    return {"claim_id": claim_id, "rating": rating, "comment": comment}
