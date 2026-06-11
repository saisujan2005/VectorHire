from __future__ import annotations

import json
from pathlib import Path

from vectorhire.data.load_data import iter_candidates
from vectorhire.utils.config import ensure_parent, load_config, resolve_path
from vectorhire.utils.text_cleaning import clean_text

try:
    from tqdm import tqdm
except ModuleNotFoundError:
    def tqdm(iterable, **_: object):
        return iterable


def _join(values: list[object]) -> str:
    return clean_text(" ".join(clean_text(v) for v in values if v is not None))


def build_candidate_views(candidate: dict) -> dict:
    profile = candidate.get("profile", {})
    career = candidate.get("career_history", [])
    education = candidate.get("education", [])
    skills = candidate.get("skills", [])
    certifications = candidate.get("certifications", [])
    languages = candidate.get("languages", [])

    profile_text = _join(
        [
            profile.get("headline"),
            profile.get("summary"),
            profile.get("current_title"),
            profile.get("current_industry"),
            profile.get("location"),
            profile.get("country"),
        ]
    )
    career_text = _join(
        [
            item.get("title", "")
            + " "
            + item.get("industry", "")
            + " "
            + item.get("description", "")
            for item in career
        ]
    )
    skills_text = _join(
        [
            f"{item.get('name', '')} {item.get('proficiency', '')}"
            for item in skills
        ]
    )
    education_text = _join(
        [
            f"{item.get('institution', '')} {item.get('degree', '')} {item.get('field_of_study', '')} {item.get('tier', '')}"
            for item in education
        ]
    )
    cert_text = _join(
        [f"{item.get('name', '')} {item.get('issuer', '')}" for item in certifications]
    )
    language_text = _join(
        [f"{item.get('language', '')} {item.get('proficiency', '')}" for item in languages]
    )

    all_text = _join(
        [profile_text, career_text, skills_text, education_text, cert_text, language_text]
    )

    return {
        "candidate_id": candidate["candidate_id"],
        "profile_text": profile_text,
        "career_text": career_text,
        "skills_text": skills_text,
        "education_text": education_text,
        "certification_text": cert_text,
        "language_text": language_text,
        "all_text": all_text,
        "raw": candidate,
    }


def flatten_candidates(limit: int | None = None) -> Path:
    config = load_config()
    output_path = ensure_parent(config["files"]["candidates_flat"])
    with open(output_path, "w", encoding="utf-8") as out:
        for idx, candidate in enumerate(tqdm(iter_candidates(), desc="Flattening")):
            if limit is not None and idx >= limit:
                break
            out.write(json.dumps(build_candidate_views(candidate), ensure_ascii=False))
            out.write("\n")
    return output_path


def iter_flat_candidates(path: str | Path | None = None):
    config = load_config()
    flat_path = resolve_path(path or config["files"]["candidates_flat"])
    with open(flat_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)
