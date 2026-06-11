from __future__ import annotations

from vectorhire.utils.text_cleaning import lower_text


def location_score(candidate: dict, requirements: dict) -> tuple[float, str]:
    profile = candidate.get("profile", {})
    signals = candidate.get("redrob_signals", {})
    location_text = lower_text(
        f"{profile.get('location', '')} {profile.get('country', '')}"
    )
    if any(loc in location_text for loc in ["pune", "noida"]):
        return 5.0, "Pune/Noida location fit"
    if any(loc in location_text for loc in requirements["preferred_locations"]):
        return 4.0, "preferred India location"
    if signals.get("willing_to_relocate"):
        return 3.5, "willing to relocate"
    if "india" in location_text:
        return 3.0, "India location"
    return 1.0, "weaker location fit"
