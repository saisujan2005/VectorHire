from __future__ import annotations

import json
import shutil
import zipfile
from pathlib import Path
from typing import Iterable

from vectorhire.data.parse_docx import docx_bytes_to_text
from vectorhire.utils.config import ensure_parent, load_config, resolve_path


NEEDED_FILES = {
    "candidates.jsonl",
    "candidate_schema.json",
    "sample_submission.csv",
    "validate_submission.py",
}


def _find_zip_entry(names: Iterable[str], suffix: str) -> str:
    matches = [name for name in names if name.endswith("/" + suffix)]
    if not matches:
        raise FileNotFoundError(f"Could not find {suffix} in challenge zip")
    return matches[0]


def prepare_raw_files() -> None:
    config = load_config()
    zip_path = Path(config["challenge_zip"])
    raw_dir = resolve_path(config["paths"]["raw_dir"])
    processed_dir = resolve_path(config["paths"]["processed_dir"])
    raw_dir.mkdir(parents=True, exist_ok=True)
    processed_dir.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(zip_path) as bundle:
        names = bundle.namelist()
        for filename in NEEDED_FILES:
            entry = _find_zip_entry(names, filename)
            target = raw_dir / filename
            if not target.exists():
                with bundle.open(entry) as src, open(target, "wb") as dst:
                    shutil.copyfileobj(src, dst)

        jd_entry = _find_zip_entry(names, "job_description.docx")
        jd_text = docx_bytes_to_text(bundle.read(jd_entry))
        ensure_parent(config["files"]["job_description_txt"]).write_text(
            jd_text, encoding="utf-8"
        )


def iter_candidates(path: str | Path | None = None):
    config = load_config()
    candidates_path = resolve_path(path or config["files"]["candidates_jsonl"])
    with open(candidates_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                yield json.loads(line)
