from __future__ import annotations

import pickle
from pathlib import Path


def load_sparse_scores(path: str | Path) -> dict[str, float]:
    with open(path, "rb") as f:
        return pickle.load(f)
