from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(script: str) -> None:
    print(f"\n=== {script} ===")
    subprocess.run([sys.executable, str(ROOT / "scripts" / script)], check=True)


def main() -> None:
    run("01_prepare_data.py")
    run("02_build_indexes.py")
    run("03_rank_candidates.py")
    run("04_validate_submission.py")


if __name__ == "__main__":
    main()
