from __future__ import annotations

from vectorhire.utils.text_cleaning import lower_text


PROFICIENCY_WEIGHT = {
    "beginner": 0.4,
    "intermediate": 0.7,
    "advanced": 0.9,
    "expert": 1.0,
}


def skill_match_score(candidate: dict, requirements: dict) -> tuple[float, list[str]]:
    skills = candidate.get("skills", [])
    skill_map = {lower_text(s.get("name")): s for s in skills}
    skill_text = " ".join(skill_map)

    must_have = requirements["must_have_skills"]
    preferred = requirements["preferred_skills"]
    matched: list[str] = []

    must_points = 0.0
    for term in must_have:
        term_l = term.lower()
        if term_l in skill_text:
            matched.append(term)
            item = next((v for k, v in skill_map.items() if term_l in k), {})
            must_points += PROFICIENCY_WEIGHT.get(item.get("proficiency", ""), 0.7)

    preferred_points = sum(1 for term in preferred if term.lower() in skill_text)
    raw = (must_points / max(len(must_have), 1)) * 24 + (
        preferred_points / max(len(preferred), 1)
    ) * 6
    return min(30.0, raw), matched[:8]
