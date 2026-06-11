from __future__ import annotations

from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]


def resolve_path(path: str | Path) -> Path:
    path = Path(path)
    if path.is_absolute():
        return path
    return ROOT / path


def load_yaml(path: str | Path) -> dict[str, Any]:
    text = resolve_path(path).read_text(encoding="utf-8")
    try:
        import yaml

        return yaml.safe_load(text)
    except ModuleNotFoundError:
        return _load_simple_yaml(text)


def load_config() -> dict[str, Any]:
    return load_yaml("configs/config.yaml")


def ensure_parent(path: str | Path) -> Path:
    path = resolve_path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def _parse_scalar(value: str) -> Any:
    value = value.strip()
    if not value:
        return ""
    if value[0] in {"'", '"'} and value[-1:] == value[0]:
        return value[1:-1]
    if value.lower() == "true":
        return True
    if value.lower() == "false":
        return False
    try:
        if "." in value:
            return float(value)
        return int(value)
    except ValueError:
        return value


def _load_simple_yaml(text: str) -> dict[str, Any]:
    """Small YAML subset loader for this repo's config files."""
    root: dict[str, Any] = {}
    stack: list[tuple[int, Any]] = [(-1, root)]

    for raw_line in text.splitlines():
        if not raw_line.strip() or raw_line.lstrip().startswith("#"):
            continue
        indent = len(raw_line) - len(raw_line.lstrip(" "))
        line = raw_line.strip()

        while stack and indent <= stack[-1][0]:
            stack.pop()
        parent = stack[-1][1]

        if line.startswith("- "):
            if not isinstance(parent, list):
                raise ValueError(f"Invalid list item outside list: {raw_line}")
            parent.append(_parse_scalar(line[2:]))
            continue

        key, _, value = line.partition(":")
        key = key.strip()
        value = value.strip()
        if value:
            parent[key] = _parse_scalar(value)
            continue

        next_container: Any = {}
        parent[key] = next_container
        stack.append((indent, next_container))

        # Convert an empty mapping to a list lazily when the next line is "- ".
        # This covers our simple config shape by peeking through the original text.
        following = [
            l
            for l in text.splitlines()[text.splitlines().index(raw_line) + 1 :]
            if l.strip() and not l.lstrip().startswith("#")
        ]
        if following:
            next_indent = len(following[0]) - len(following[0].lstrip(" "))
            if next_indent > indent and following[0].strip().startswith("- "):
                parent[key] = []
                stack[-1] = (indent, parent[key])

    return root
