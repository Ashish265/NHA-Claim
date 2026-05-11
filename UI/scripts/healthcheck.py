from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.pipeline import load_application_state
from src.models import ClaimMode


if __name__ == "__main__":
    state = load_application_state(ClaimMode.MOCK)
    print({"status": "healthy", "claims": len(state.claims)})
