from __future__ import annotations

from vectorhire.ranking.recruiter_score import ScoreBreakdown


def lightweight_rerank_score(
    retrieval_score: float,
    breakdown: ScoreBreakdown,
) -> float:
    # Deterministic stand-in for final local reranking. This favors strong recruiter
    # evidence while preserving some retrieval signal for JD-specific semantic fit.
    retrieval_component = min(1.0, max(0.0, retrieval_score)) * 10.0
    career_bonus = 0.2 * breakdown.career_relevance
    skill_bonus = 0.1 * breakdown.skill_match
    return breakdown.total + retrieval_component + career_bonus + skill_bonus
