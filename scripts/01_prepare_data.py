from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vectorhire.data.load_data import prepare_raw_files  # noqa: E402
from vectorhire.features.text_builder import flatten_candidates  # noqa: E402


def main() -> None:
    prepare_raw_files()
    output = flatten_candidates()
    print(f"Prepared flattened candidates: {output}")


if __name__ == "__main__":
    main()
