from __future__ import annotations

import re
import unicodedata


SPACE_RE = re.compile(r"\s+")


def clean_text(value: object) -> str:
    if value is None:
        return ""
    text = str(value)
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("\u2014", " ").replace("\u2013", " ")
    text = text.replace("/", " ").replace("|", " ")
    text = SPACE_RE.sub(" ", text)
    return text.strip()


def lower_text(value: object) -> str:
    return clean_text(value).lower()


def contains_any(text: str, terms: list[str]) -> bool:
    text = lower_text(text)
    return any(term.lower() in text for term in terms)
