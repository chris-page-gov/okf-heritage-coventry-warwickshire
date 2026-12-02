#!/usr/bin/env python3
"""Check the frozen synthetic fixture's provenance hash projection."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path


SOURCE_RELATIVE = Path(
    "evaluation-foundry/fixtures/heritage-warwickshire/synthetic/source-snapshot.json"
)
EXPECTED_SOURCE_SHA256 = (
    "2387c0a34a1f3581c60620b1cfa90371b702ef6a6002d264a8f1268780a52875"
)
EXPECTED_CANONICAL_SNAPSHOT_SHA256 = (
    "ccce5a06fea90f8f9e92a15c07870fabab860cc453dcb7da9aa3733c3a2ad7c6"
)


def check(root: Path) -> list[str]:
    errors: list[str] = []
    source_path = root / SOURCE_RELATIVE
    if not source_path.is_file():
        return [f"missing synthetic source fixture: {source_path}"]
    source_bytes = source_path.read_bytes()
    source_hash = hashlib.sha256(source_bytes).hexdigest()
    if source_hash != EXPECTED_SOURCE_SHA256:
        errors.append(
            "synthetic source fixture changed; review the expected snapshot hash: "
            f"{source_hash}"
        )

    projected_hash = (root / "synthetic" / "walkthrough-data.json")
    if not projected_hash.is_file():
        return errors + [f"missing synthetic walkthrough projection: {projected_hash}"]
    projection = json.loads(projected_hash.read_text(encoding="utf-8"))
    observed = projection.get("source_snapshot_canonical_sha256")
    if observed != EXPECTED_CANONICAL_SNAPSHOT_SHA256:
        errors.append(
            "synthetic walkthrough source_snapshot_canonical_sha256 does not bind "
            "the frozen source fixture: "
            f"expected {EXPECTED_CANONICAL_SNAPSHOT_SHA256}, observed {observed!r}"
        )
    contexts = (
        Path("synthetic/ai-context.md"),
        Path("synthetic/ai-context.html"),
    )
    for relative in contexts:
        context_path = root / relative
        if not context_path.is_file():
            errors.append(f"missing synthetic AI context: {context_path}")
            continue
        if EXPECTED_CANONICAL_SNAPSHOT_SHA256 not in context_path.read_text(
            encoding="utf-8"
        ):
            errors.append(
                f"synthetic AI context does not carry the fixture hash: {relative}"
            )
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "site",
        help="site root to validate, including a candidate export",
    )
    args = parser.parse_args()
    errors = check(args.root.resolve())
    if errors:
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print("Synthetic snapshot hash projection passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
