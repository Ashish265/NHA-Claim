from __future__ import annotations


def validate_claim_id(claim_id: str) -> bool:
    return bool(claim_id and len(claim_id) <= 80 and all(ch.isalnum() or ch in "-_" for ch in claim_id))
