from __future__ import annotations


def enforce_evidence_bound_answer(answer: str, has_evidence: bool) -> str:
    if has_evidence:
        return answer
    return f"{answer}\n\nEvidence is incomplete; route to manual review."
