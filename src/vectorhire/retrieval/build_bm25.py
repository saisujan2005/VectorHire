from __future__ import annotations

import math
import pickle
import re
from collections import Counter, defaultdict
from pathlib import Path

from vectorhire.features.text_builder import iter_flat_candidates
from vectorhire.utils.config import ensure_parent, load_config, load_yaml, resolve_path
from vectorhire.utils.text_cleaning import lower_text


TOKEN_RE = re.compile(r"[a-z0-9+#.]+")


def tokenize(text: str) -> list[str]:
    tokens = TOKEN_RE.findall(lower_text(text))
    bigrams = [f"{a} {b}" for a, b in zip(tokens, tokens[1:])]
    return tokens + bigrams


def _query_terms(jd_text: str, requirements: dict) -> set[str]:
    seed = " ".join(
        [
            jd_text,
            " ".join(requirements["must_have_skills"]),
            " ".join(requirements["preferred_skills"]),
            " ".join(requirements["positive_phrases"]),
            " ".join(requirements["role_titles"]["strong"]),
            " ".join(requirements["role_titles"]["adjacent"]),
        ]
    )
    terms = set(tokenize(seed))
    # Keep terms that are useful for retrieval and avoid noisy JD prose.
    important = set(tokenize(" ".join(requirements["must_have_skills"] + requirements["preferred_skills"])))
    important.update(tokenize(" ".join(requirements["positive_phrases"])))
    important.update(t for t in terms if len(t) >= 5)
    return important


def _collect_view_stats(rows: list[dict], view: str, query_terms: set[str]):
    doc_counters: list[Counter] = []
    df: Counter = Counter()
    lengths: list[int] = []
    for row in rows:
        tokens = tokenize(row[view])
        lengths.append(max(1, len(tokens)))
        counter = Counter(t for t in tokens if t in query_terms)
        doc_counters.append(counter)
        for term in counter:
            df[term] += 1
    return doc_counters, df, lengths


def _bm25_scores(doc_counters: list[Counter], df: Counter, lengths: list[int]) -> list[float]:
    n_docs = len(doc_counters)
    avg_len = sum(lengths) / max(n_docs, 1)
    k1 = 1.4
    b = 0.75
    scores: list[float] = []
    for counter, doc_len in zip(doc_counters, lengths):
        score = 0.0
        for term, tf in counter.items():
            term_df = df[term]
            idf = math.log(1 + (n_docs - term_df + 0.5) / (term_df + 0.5))
            denom = tf + k1 * (1 - b + b * doc_len / avg_len)
            score += idf * (tf * (k1 + 1)) / denom
        scores.append(score)
    return scores


def _normalize(scores: list[float]) -> list[float]:
    max_score = max(scores) if scores else 0.0
    if max_score <= 0:
        return [0.0 for _ in scores]
    return [s / max_score for s in scores]


def build_sparse_retriever() -> Path:
    config = load_config()
    requirements = load_yaml("configs/jd_requirements.yaml")
    jd_text = resolve_path(config["files"]["job_description_txt"]).read_text(
        encoding="utf-8"
    )
    query_terms = _query_terms(jd_text, requirements)
    rows = list(iter_flat_candidates())
    candidate_ids = [row["candidate_id"] for row in rows]

    fused = defaultdict(float)
    view_weights = {
        "profile_text": float(config["retrieval"].get("sparse_profile_weight", 0.25)),
        "career_text": float(config["retrieval"].get("sparse_career_weight", 0.45)),
        "skills_text": float(config["retrieval"].get("sparse_skills_weight", 0.30)),
    }

    for view, weight in view_weights.items():
        counters, df, lengths = _collect_view_stats(rows, view, query_terms)
        scores = _normalize(_bm25_scores(counters, df, lengths))
        for cid, score in zip(candidate_ids, scores):
            if score > 0:
                fused[cid] += weight * score

    ranked = dict(
        sorted(fused.items(), key=lambda item: item[1], reverse=True)[
            : int(config["retrieval"]["top_k"])
        ]
    )
    output = ensure_parent(config["files"]["sparse_index"])
    with open(output, "wb") as f:
        pickle.dump(ranked, f)
    return output
