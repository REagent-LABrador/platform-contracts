#!/usr/bin/env python3
"""Validate module outputs against the shared LABrador interpretability schema."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas" / "interpretability.schema.json"
REQUIRED_KEYS = {
    "schema_version",
    "headline",
    "metrics",
    "steps",
    "evidence",
    "assumptions",
    "uncertainty",
    "limitations",
    "counterfactuals",
    "lineage",
    "extensions",
}


def _read_json(path: Path) -> Any:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def interpretability_from(document: Any) -> Any:
    """Return a full output's block, or accept a direct fixture object."""
    if not isinstance(document, dict):
        raise ValueError("document must be a JSON object")
    if "interpretability" in document:
        return document["interpretability"]
    if REQUIRED_KEYS.issubset(document):
        return document
    raise ValueError("document has no .interpretability object")


def validate_path(path: Path, validator: Draft202012Validator) -> list[str]:
    try:
        block = interpretability_from(_read_json(path))
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        return [str(exc)]

    messages: list[str] = []
    for error in sorted(validator.iter_errors(block), key=lambda item: list(item.path)):
        location = ".".join(str(part) for part in error.absolute_path) or "<root>"
        messages.append(f"{location}: {error.message}")
    return messages


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("documents", type=Path, nargs="+")
    args = parser.parse_args(argv)

    schema = _read_json(SCHEMA_PATH)
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    failed = False
    for path in args.documents:
        errors = validate_path(path, validator)
        if errors:
            failed = True
            print(f"FAIL {path}", file=sys.stderr)
            for error in errors:
                print(f"  {error}", file=sys.stderr)
        else:
            print(f"PASS {path}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
