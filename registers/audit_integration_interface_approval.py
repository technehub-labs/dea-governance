#!/usr/bin/env python3
"""Audit every Integration Interface lifecycle/approval pair in an immutable snapshot."""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

import yaml

ALLOWED_APPROVALS = {
    "proposed": {"proposed", "under_review"},
    "planned": {"approved"},
    "active": {"approved"},
    "deprecated": {"approved"},
    "retired": {"approved"},
}



def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-record-count", type=int, default=627)
    args = parser.parse_args()

    root = args.snapshot.resolve()
    records = sorted(root.glob("entities/v1-alpha/interfaces/*/*/interface.yaml"))
    pair_counts: Counter[str] = Counter()
    invalid: list[dict] = []
    non_production: list[dict] = []
    ids: dict[str, str] = {}
    duplicate_ids: list[dict] = []

    for path in records:
        relative = path.relative_to(root).as_posix()
        row = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        if not isinstance(row, dict):
            invalid.append({"path": relative, "reason": "record root is not a mapping"})
            continue

        entity_id = row.get("id")
        lifecycle = str(row.get("lifecycle_status") or "").strip().lower()
        governance = row.get("governance") or {}
        approval = governance.get("approval_status") if isinstance(governance, dict) else None
        approval = str(approval or "").strip().lower()
        pair = f"{lifecycle or '<missing>'}/{approval or '<missing>'}"
        pair_counts[pair] += 1

        if not isinstance(entity_id, str) or not entity_id.strip():
            invalid.append({"path": relative, "reason": "missing canonical id"})
        elif entity_id in ids:
            duplicate_ids.append({
                "entity_id": entity_id,
                "first_path": ids[entity_id],
                "duplicate_path": relative,
            })
        else:
            ids[entity_id] = relative

        conformant = lifecycle in ALLOWED_APPROVALS and approval in ALLOWED_APPROVALS[lifecycle]
        production_referenceable = conformant and lifecycle == "active" and approval == "approved"
        if not conformant:
            expected = ", ".join(sorted(ALLOWED_APPROVALS.get(lifecycle, set()))) or "supported lifecycle"
            invalid.append({
                "entity_id": entity_id,
                "path": relative,
                "lifecycle_status": lifecycle or None,
                "approval_status": approval or None,
                "reason": f"approval status '{approval or 'missing'}' is incompatible with lifecycle '{lifecycle or 'missing'}' (expected: {expected})",
            })
        elif not production_referenceable:
            non_production.append({
                "entity_id": entity_id,
                "path": relative,
                "lifecycle_status": lifecycle,
                "approval_status": approval,
            })

    report = {
        "schema_version": "1.0.0",
        "catalogue": "technehub-labs/dea-catalog-integration-interfaces",
        "snapshot_revision": __import__("subprocess").check_output(
            ["git", "-C", str(root), "rev-parse", "HEAD"], text=True
        ).strip(),
        "declaration_glob": "entities/v1-alpha/interfaces/*/*/interface.yaml",
        "summary": {
            "record_count": len(records),
            "unique_id_count": len(ids),
            "expected_record_count": args.expected_record_count,
            "pair_counts": dict(sorted(pair_counts.items())),
            "nonconformant_pair_count": len(invalid),
            "duplicate_id_count": len(duplicate_ids),
            "conformant_but_not_production_referenceable_count": len(non_production),
            "production_referenceable_count": len(records) - len(invalid) - len(non_production),
        },
        "nonconformant_records": invalid,
        "duplicate_ids": duplicate_ids,
        "conformant_non_production_records": non_production,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report["summary"], indent=2, sort_keys=True))

    if len(records) != args.expected_record_count:
        raise SystemExit(
            f"Expected {args.expected_record_count} interface records; found {len(records)}"
        )
    if duplicate_ids:
        raise SystemExit(f"Found {len(duplicate_ids)} duplicate canonical interface identifiers")
    if len(ids) != len(records):
        raise SystemExit(f"Only {len(ids)} of {len(records)} records have unique canonical identifiers")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
