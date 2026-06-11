from __future__ import annotations


def dense_search_available() -> bool:
    try:
        import faiss  # noqa: F401
        import sentence_transformers  # noqa: F401
    except Exception:
        return False
    return True


def explain_dense_status() -> str:
    if dense_search_available():
        return "Dense retrieval dependencies are available; add BGE/FAISS build here."
    return "Dense retrieval skipped: sentence-transformers/faiss-cpu not available locally."
