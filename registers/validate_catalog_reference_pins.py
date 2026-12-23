#!/usr/bin/env python3
"""Preflight CR-024 pin manifests before any catalogue snapshot is fetched.

Operational manifests must identify the portfolio-owned repository, carry
full immutable commit SHAs for both temporal views, and include explicit
catalogue-owner confirmation of the declaration surface and lifecycle semantics.
"""
from __future__ import annotations

import argparse
import json
import re
from datetime import date
from pathlib import Path, PurePosixPath
from typing import Any

import yaml

SHA = re.compile(r"^[0-9a-f]{40}$")
REPOSITORY = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


def fail(errors: list[str], where: str, message: str) -> None:
    errors.append(f"{where}: {message}")


def validate(manifest: dict[str, Any], portfolio: dict[str, Any], manifest_path: Path, adoption: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if manifest.get("schema_version") != "1.0.0":
        fail(errors, "manifest", "schema_version must be '1.0.0'")

    rows = portfolio.get("catalogs", [])
    if not isinstance(rows, list):
        fail(errors, "portfolio", "catalogs must be a list")
        rows = []
    ownership = {
        row.get("catalog_id"): f"technehub-labs/{row.get('repo')}"
        for row in rows if isinstance(row, dict) and row.get("catalog_id") and row.get("repo")
    }

    adoption_rows = adoption.get("catalogs", [])
    if not isinstance(adoption_rows, list):
        fail(errors, "adoption.catalogs", "must be a list")
        adoption_rows = []
    adoption_by_id = {
        row.get("catalog_id"): row for row in adoption_rows
        if isinstance(row, dict) and row.get("catalog_id")
    }

    catalogs = manifest.get("catalogs")
    if not isinstance(catalogs, dict) or not catalogs:
        fail(errors, "manifest.catalogs", "must be a non-empty mapping")
        return errors

    used_paths: dict[Path, str] = {}
    base = manifest_path.resolve().parent
    for catalog_id, spec in catalogs.items():
        where = f"catalogs.{catalog_id}"
        if catalog_id not in ownership:
            fail(errors, where, "catalog_id is not present in the portfolio register")
        if not isinstance(spec, dict):
            fail(errors, where, "catalog entry must be a mapping")
            continue

        adoption_row = adoption_by_id.get(catalog_id)
        if adoption_row is None:
            fail(errors, where, "catalog_id is not enrolled in the central adoption register")
        else:
            if adoption_row.get("repository") != spec.get("repository"):
                fail(errors, where, "repository does not match the central adoption register")
            if adoption_row.get("adoption_state") != "owner_confirmed":
                fail(errors, where, "catalogue adoption register state must be 'owner_confirmed'")
            evidence = adoption_row.get("owner_evidence")
            if not isinstance(evidence, dict):
                fail(errors, where, "central owner_evidence is required")
                evidence = {}
            for key in ("confirmed_by", "evidence"):
                if not isinstance(evidence.get(key), str) or not evidence[key].strip():
                    fail(errors, where, f"central owner_evidence.{key} must be a non-empty string")
            manifest_confirmation = spec.get("owner_confirmation")
            if not isinstance(manifest_confirmation, dict):
                fail(errors, where, "manifest owner_confirmation is required")
            else:
                if manifest_confirmation.get("status") != "confirmed":
                    fail(errors, where, "manifest owner_confirmation.status must be 'confirmed'")
                for key in ("confirmed_by", "confirmed_at", "evidence"):
                    if manifest_confirmation.get(key) != evidence.get(key):
                        fail(errors, where, f"manifest owner_confirmation.{key} does not match central owner evidence")
            try:
                date.fromisoformat(str(evidence.get("confirmed_at")))
            except (TypeError, ValueError):
                fail(errors, where, "central owner_evidence.confirmed_at must be an ISO date")
            confirmed_declaration = adoption_row.get("confirmed_declaration")
            if not isinstance(confirmed_declaration, dict):
                fail(errors, where, "central confirmed_declaration is required")
            elif spec.get("declaration", {}) != confirmed_declaration:
                fail(errors, where, "declaration does not match owner-confirmed central declaration")
            approved_pin = adoption_row.get("pin")
            if not isinstance(approved_pin, dict):
                fail(errors, where, "central approved pin pair is required")
            else:
                comparisons = {
                    "pinned_version": ("pinned", "version"),
                    "pinned_commit": ("pinned", "commit"),
                    "current_version": ("current", "version"),
                    "current_commit": ("current", "commit"),
                }
                for register_key, (view, manifest_key) in comparisons.items():
                    if not approved_pin.get(register_key):
                        fail(errors, where, f"central pin.{register_key} must be populated")
                    elif not isinstance(spec.get(view), dict) or spec[view].get(manifest_key) != approved_pin[register_key]:
                        fail(errors, where, f"{view}.{manifest_key} does not match the central approved pin")

        repository = spec.get("repository")
        if not isinstance(repository, str) or not REPOSITORY.fullmatch(repository):
            fail(errors, where, "repository must be an owner/repository name")
        elif catalog_id in ownership and repository != ownership[catalog_id]:
            fail(errors, where, f"repository must match portfolio ownership ({ownership[catalog_id]})")

        confirmation = spec.get("owner_confirmation")
        if not isinstance(confirmation, dict):
            fail(errors, where, "owner_confirmation is required")
        else:
            if confirmation.get("status") != "confirmed":
                fail(errors, where, "owner_confirmation.status must be 'confirmed' before operational use")
            for key in ("confirmed_by", "evidence"):
                value = confirmation.get(key)
                if not isinstance(value, str) or not value.strip():
                    fail(errors, where, f"owner_confirmation.{key} must be a non-empty string")
            confirmed_at = confirmation.get("confirmed_at")
            try:
                date.fromisoformat(str(confirmed_at))
            except (TypeError, ValueError):
                fail(errors, where, "owner_confirmation.confirmed_at must be an ISO date (YYYY-MM-DD)")

        declaration = spec.get("declaration", {})
        if not isinstance(declaration, dict):
            fail(errors, where, "declaration must be a mapping")
            declaration = {}
        selectors = [key for key in ("path", "paths_glob", "records_glob", "paths_from_index") if declaration.get(key)]
        if len(selectors) > 1:
            fail(errors, where, "declaration may specify only one of path, paths_glob, records_glob or paths_from_index")
        for key in ("entities_path", "id_field", "lifecycle_field"):
            value = declaration.get(key)
            if value is not None and (not isinstance(value, str) or not value.strip()):
                fail(errors, where, f"declaration.{key} must be a non-empty string")
        if "admission_field" in declaration:
            value = declaration["admission_field"]
            if value is not None and (not isinstance(value, str) or not value.strip()):
                fail(errors, where, "declaration.admission_field must be a non-empty string or null")
        if "approval_field" in declaration:
            value = declaration["approval_field"]
            if value is not None and (not isinstance(value, str) or not value.strip()):
                fail(errors, where, "declaration.approval_field must be a non-empty dotted path or null")

        if declaration.get("paths_from_index"):
            for key in ("index_entries_path", "index_file_field"):
                value = declaration.get(key, "domains" if key == "index_entries_path" else "index")
                if not isinstance(value, str) or not value.strip():
                    fail(errors, where, f"declaration.{key} must be a non-empty string")
            index_path = PurePosixPath(declaration["paths_from_index"])
            if index_path.is_absolute() or ".." in index_path.parts:
                fail(errors, where, "declaration.paths_from_index must stay within the snapshot")

        for view in ("pinned", "current"):
            item = spec.get(view)
            view_where = f"{where}.{view}"
            if not isinstance(item, dict):
                fail(errors, view_where, "snapshot declaration is required")
                continue
            version = item.get("version")
            if not isinstance(version, str) or not version.strip():
                fail(errors, view_where, "version must be a non-empty immutable catalogue version label")
            commit = str(item.get("commit", "")).lower()
            if not SHA.fullmatch(commit):
                fail(errors, view_where, "commit must be a full 40-character Git SHA")
            raw_path = item.get("path")
            if not isinstance(raw_path, str) or not raw_path.strip():
                fail(errors, view_where, "path must be a non-empty relative path")
                continue
            relative = PurePosixPath(raw_path)
            if relative.is_absolute() or ".." in relative.parts:
                fail(errors, view_where, "path must not be absolute or traverse parent directories")
                continue
            destination = (base / raw_path).resolve()
            try:
                destination.relative_to(base)
            except ValueError:
                fail(errors, view_where, "resolved path escapes the manifest directory")
                continue
            previous = used_paths.get(destination)
            if previous:
                fail(errors, view_where, f"snapshot path is also used by {previous}")
            else:
                used_paths[destination] = view_where

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pins", type=Path, required=True)
    parser.add_argument("--portfolio", type=Path, default=Path(__file__).with_name("catalog-portfolio.yaml"))
    parser.add_argument("--adoption", type=Path, default=Path(__file__).with_name("catalog-reference-adoption.yaml"))
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()

    try:
        manifest = yaml.safe_load(args.pins.read_text(encoding="utf-8")) or {}
        portfolio = yaml.safe_load(args.portfolio.read_text(encoding="utf-8")) or {}
        adoption = yaml.safe_load(args.adoption.read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError) as exc:
        print(json.dumps({"valid": False, "errors": [str(exc)]}, indent=2))
        return 1

    if not isinstance(manifest, dict) or not isinstance(portfolio, dict) or not isinstance(adoption, dict):
        errors = ["manifest and portfolio root documents must be mappings"]
    else:
        errors = validate(manifest, portfolio, args.pins, adoption)
    result = {"schema_version": "1.0.0", "valid": not errors, "errors": errors}
    rendered = json.dumps(result, indent=2) + "\n"
    if args.report:
        args.report.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
