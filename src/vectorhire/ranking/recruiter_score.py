from __future__ import annotations

from dataclasses import dataclass

from vectorhire.features.behavioral_features import (
    activity_availability_score,
    behavioral_score,
    inactive_candidate,
)
from vectorhire.features.career_features import (
    career_relevance_score,
    consulting_only_penalty,
    experience_fit_score,
)
from vectorhire.features.location_features import location_score
from vectorhire.features.skill_features import skill_match_score
from vectorhire.utils.config import load_yaml
from vectorhire.utils.text_cleaning import lower_text


@dataclass
class ScoreBreakdown:
    total: float
    skill_match: float
    experience_fit: float
    career_relevance: float
    behavioral_signals: float
    activity_availability: float
    location_fit: float
    penalties: float
    evidence: list[str]
    concerns: list[str]


def _keyword_stuffing(candidate: dict, career_score: float, skill_score: float) -> bool:
    title = lower_text(candidate.get("profile", {}).get("current_title"))
    relevant_titles = ["engineer", "scientist", "ml", "ai", "data", "search", "software"]
    return skill_score > 18 and career_score < 7 and not any(t in title for t in relevant_titles)


def score_candidate(candidate: dict) -> ScoreBreakdown:
    requirements = load_yaml("configs/jd_requirements.yaml")
    penalties_config = load_yaml("configs/scoring_weights.yaml")["penalties"]
    signals = candidate.get("redrob_signals", {})

    skill_score, skill_hits = skill_match_score(candidate, requirements)
    exp_score, exp_note = experience_fit_score(candidate)
    career_score, career_evidence = career_relevance_score(candidate, requirements)
    beh_score, beh_evidence = behavioral_score(signals)
    activity_score, activity_evidence = activity_availability_score(signals)
    loc_score, loc_note = location_score(candidate, requirements)

    concerns: list[str] = []
    penalties = 0.0
    if consulting_only_penalty(candidate, requirements):
        penalties += penalties_config["consulting_only"]
        concerns.append("consulting-only career pattern")
    if inactive_candidate(signals):
        penalties += penalties_config["inactive"]
        concerns.append("weak recent activity/response signal")
    if int(signals.get("notice_period_days") or 0) > 90:
        penalties += penalties_config["long_notice"]
        concerns.append("long notice period")
    if _keyword_stuffing(candidate, career_score, skill_score):
        penalties += penalties_config["keyword_stuffing"]
        concerns.append("AI skills are not backed by career history")

    text = lower_text(
        f"{candidate.get('profile', {}).get('summary', '')} "
        + " ".join(item.get("description", "") for item in candidate.get("career_history", []))
    )
    if any(term in text for term in requirements["negative_phrases"]):
        penalties += penalties_config["non_relevant_domain"]
        concerns.append("possible non-core AI/retrieval domain emphasis")

    evidence = []
    evidence.extend(skill_hits[:4])
    evidence.append(exp_note)
    evidence.extend(career_evidence[:4])
    evidence.extend(beh_evidence[:3])
    evidence.extend(activity_evidence[:2])
    evidence.append(loc_note)

    total = (
        skill_score
        + exp_score
        + career_score
        + beh_score
        + activity_score
        + loc_score
        - penalties
    )
    return ScoreBreakdown(
        total=max(0.0, min(100.0, total)),
        skill_match=skill_score,
        experience_fit=exp_score,
        career_relevance=career_score,
        behavioral_signals=beh_score,
        activity_availability=activity_score,
        location_fit=loc_score,
        penalties=penalties,
        evidence=list(dict.fromkeys([e for e in evidence if e])),
        concerns=list(dict.fromkeys(concerns)),
    )
