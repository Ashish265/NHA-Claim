from __future__ import annotations


def estimate_stage_cost(stage: str, units: int, unit_cost: float) -> dict:
    return {"stage": stage, "units": units, "estimated_cost": round(units * unit_cost, 4)}
