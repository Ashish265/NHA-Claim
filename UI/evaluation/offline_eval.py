from __future__ import annotations

import json
from pathlib import Path


def load_golden_dataset() -> list[dict]:
    path = Path(__file__).with_name("golden_dataset.json")
    return json.loads(path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    print(f"Loaded {len(load_golden_dataset())} golden claims")
