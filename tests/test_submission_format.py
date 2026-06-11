from __future__ import annotations

import csv


def test_submission_header(tmp_path):
    path = tmp_path / "sample.csv"
    path.write_text("candidate_id,rank,score,reasoning\n", encoding="utf-8")
    with open(path, "r", encoding="utf-8", newline="") as f:
        header = next(csv.reader(f))
    assert header == ["candidate_id", "rank", "score", "reasoning"]
