from __future__ import annotations

from vectorhire.ranking.recruiter_score import ScoreBreakdown


def make_reason(candidate: dict, breakdown: ScoreBreakdown) -> str:
    profile = candidate.get("profile", {})
    signals = candidate.get("redrob_signals", {})
    title = profile.get("current_title", "Candidate")
    years = float(profile.get("years_of_experience") or 0)

    strengths = [e for e in breakdown.evidence if e][:5]
    response_rate = float(signals.get("recruiter_response_rate") or 0)
    notice = signals.get("notice_period_days")
    location = profile.get("location") or profile.get("country") or "location not specified"

    score_bits = (
        f"skills {breakdown.skill_match:.0f}/30, "
        f"experience {breakdown.experience_fit:.0f}/20, "
        f"career {breakdown.career_relevance:.0f}/20"
    )
    reason = (
        f"{title} with {years:.1f} years in {location}; {score_bits}. "
        f"Evidence: {', '.join(strengths)}. "
        f"Response rate {response_rate:.0%}"
    )
    if notice is not None:
        reason += f", notice {notice} days."
    else:
        reason += "."
    if breakdown.concerns:
        reason += f" Concern: {breakdown.concerns[0]}."
    else:
        reason += " Strong overall fit for the retrieval/ranking-heavy AI role."
    return reason[:450]
