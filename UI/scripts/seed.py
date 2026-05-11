from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.mock_data import build_mock_claims


if __name__ == "__main__":
    print(f"Seeded {len(build_mock_claims())} mock claims")
