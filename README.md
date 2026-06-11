# VectorHire Candidate Ranker

CPU-friendly candidate ranking system for the Redrob Intelligent Candidate Discovery & Ranking Challenge.

The pipeline is designed around the challenge constraints: no network during ranking, CPU only, top-100 output, and reproducible local execution.

## Architecture

```text
Job Description
  -> JD understanding
  -> BM25 / TF-IDF retrieval
  -> optional dense retrieval artifacts
  -> reciprocal rank fusion
  -> recruiter scorecard
  -> top-500 lightweight rerank
  -> final top-100 CSV with grounded reasoning
```

## Quick Start

Place the challenge zip at the path in `configs/config.yaml`, or update the config.

```bash
python scripts/run_all.py
```

Individual steps:

```bash
python scripts/01_prepare_data.py
python scripts/02_build_indexes.py
python scripts/03_rank_candidates.py
python scripts/04_validate_submission.py
```

The final file is written to `outputs/submission.csv`.

## Notes

- The first version uses local sparse retrieval and deterministic feature scoring so it can run without external APIs.
- If `sentence-transformers` and `faiss-cpu` are installed, dense retrieval can be added in `src/vectorhire/retrieval/dense_search.py`.
- Reasoning strings are generated from actual candidate fields only.
