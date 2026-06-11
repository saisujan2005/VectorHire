from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vectorhire.utils.config import load_config, resolve_path  # noqa: E402


def main() -> None:
    config = load_config()
    validator_path = resolve_path("data/raw/validate_submission.py")
    submission_path = resolve_path(config["files"]["submission"])

    spec = importlib.util.spec_from_file_location("challenge_validator", validator_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load validator from {validator_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    errors = module.validate_submission(submission_path)
    if errors:
        print(f"Validation failed ({len(errors)} issue(s)):")
        for error in errors:
            print(f"- {error}")
        raise SystemExit(1)
    print("Submission is valid.")


if __name__ == "__main__":
    main()
