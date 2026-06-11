from __future__ import annotations

import csv
from dataclasses import asdict

from vectorhire.features.text_builder import iter_flat_candidates
from vectorhire.ranking.reasoning import make_reason
from vectorhire.ranking.recruiter_score import score_candidate
from vectorhire.ranking.reranker import lightweight_rerank_score
from vectorhire.retrieval.hybrid_search import retrieve_candidates
from vectorhire.utils.config import ensure_parent, load_config


def rank_candidates() -> list[dict]:
    config = load_config()
    retrieval = retrieve_candidates()
    shortlisted_ids = set(retrieval)
    rows: list[dict] = []

    for row in iter_flat_candidates():
        cid = row["candidate_id"]
        if cid not in shortlisted_ids:
            continue
        candidate = row["raw"]
        breakdown = score_candidate(candidate)
        rows.append(
            {
                "candidate_id": cid,
                "candidate": candidate,
                "retrieval_score": retrieval[cid],
                "scorecard": breakdown,
                "scorecard_dict": asdict(breakdown),
            }
        )

    shortlist_k = int(config["ranking"]["shortlist_k"])
    rows.sort(
        key=lambda r: (
            r["scorecard"].total + 8.0 * r["retrieval_score"],
            r["candidate_id"],
        ),
        reverse=True,
    )
    rows = rows[:shortlist_k]

    for row in rows:
        row["final_score"] = lightweight_rerank_score(
            row["retrieval_score"], row["scorecard"]
        )

    rows.sort(key=lambda r: (-r["final_score"], r["candidate_id"]))
    final_k = int(config["ranking"]["final_k"])
    return rows[:final_k]


def write_submission() -> str:
    config = load_config()
    rows = rank_candidates()
    output = ensure_parent(config["files"]["submission"])
    max_score = max((row["final_score"] for row in rows), default=1.0)
    min_score = min((row["final_score"] for row in rows), default=0.0)
    span = max(max_score - min_score, 1e-9)

    with open(output, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f, fieldnames=["candidate_id", "rank", "score", "reasoning"]
        )
        writer.writeheader()
        for rank, row in enumerate(rows, start=1):
            normalized = 0.50 + 0.49 * ((row["final_score"] - min_score) / span)
            writer.writerow(
                {
                    "candidate_id": row["candidate_id"],
                    "rank": rank,
                    "score": f"{normalized:.6f}",
                    "reasoning": make_reason(row["candidate"], row["scorecard"]),
                }
            )
    return str(output)
