from __future__ import annotations

from vectorhire.utils.text_cleaning import lower_text


def _company_names(candidate: dict) -> list[str]:
    names = []
    for item in candidate.get("career_history", []):
        company = lower_text(item.get("company"))
        if company:
            names.append(company)
    return names


def experience_fit_score(candidate: dict) -> tuple[float, str]:
    years = float(candidate.get("profile", {}).get("years_of_experience") or 0)
    if 5 <= years <= 9:
        score = 20.0
        note = f"{years:.1f} years in target range"
    elif 4 <= years < 5 or 9 < years <= 11:
        score = 15.0
        note = f"{years:.1f} years near target range"
    elif 3 <= years < 4 or 11 < years <= 14:
        score = 9.0
        note = f"{years:.1f} years outside ideal range"
    else:
        score = 4.0
        note = f"{years:.1f} years far from ideal range"
    return score, note


def career_relevance_score(candidate: dict, requirements: dict) -> tuple[float, list[str]]:
    profile = candidate.get("profile", {})
    title = lower_text(profile.get("current_title"))
    text = lower_text(
        " ".join(
            [
                profile.get("headline", ""),
                profile.get("summary", ""),
                " ".join(
                    f"{item.get('title', '')} {item.get('description', '')} {item.get('industry', '')}"
                    for item in candidate.get("career_history", [])
                ),
            ]
        )
    )

    evidence: list[str] = []
    score = 0.0
    if any(t in title for t in requirements["role_titles"]["strong"]):
        score += 6
        evidence.append("relevant AI/ML title")
    elif any(t in title for t in requirements["role_titles"]["adjacent"]):
        score += 3
        evidence.append("adjacent engineering title")

    for phrase in requirements["positive_phrases"]:
        if phrase in text:
            score += 1.4
            evidence.append(phrase)

    core_terms = ["retrieval", "ranking", "recommendation", "search", "embedding", "vector"]
    core_hits = [term for term in core_terms if term in text]
    score += min(8, len(core_hits) * 2)
    evidence.extend(core_hits)

    if "python" in text:
        score += 2
        evidence.append("python")

    return min(20.0, score), list(dict.fromkeys(evidence))[:8]


def consulting_only_penalty(candidate: dict, requirements: dict) -> bool:
    companies = _company_names(candidate)
    if not companies:
        return False
    consulting = requirements.get("consulting_companies", [])
    return all(any(c in company for c in consulting) for company in companies)
