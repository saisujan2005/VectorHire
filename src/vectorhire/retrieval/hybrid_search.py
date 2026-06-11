from __future__ import annotations

from vectorhire.retrieval.bm25_search import load_sparse_scores
from vectorhire.utils.config import load_config, resolve_path


def retrieve_candidates() -> dict[str, float]:
    config = load_config()
    return load_sparse_scores(resolve_path(config["files"]["sparse_index"]))
