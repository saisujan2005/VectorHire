from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vectorhire.ranking.final_ranker import write_submission  # noqa: E402


def main() -> None:
    output = write_submission()
    print(f"Wrote submission: {output}")


if __name__ == "__main__":
    main()
