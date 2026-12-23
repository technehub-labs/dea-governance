from pathlib import Path

import yaml

from validate_catalog_reference_pins import validate


SHA_A = "a" * 40
SHA_B = "b" * 40


def base_documents(tmp_path: Path):
    portfolio = {"catalogs": [{"repo": "dea-catalog-skills", "catalog_id": "urn:opendea:catalog:skills"}]}
    manifest = {
        "schema_version": "1.0.0",
        "catalogs": {
            "urn:opendea:catalog:skills": {
                "repository": "technehub-labs/dea-catalog-skills",
                "owner_confirmation": {
                    "status": "confirmed",
                    "confirmed_by": "catalog-steward",
                    "confirmed_at": "2026-12-23",
                    "evidence": "https://github.com/technehub-labs/dea-catalog-skills/issues/12",
                },
                "pinned": {"version": "1.0.0", "commit": SHA_A, "path": "snapshots/skills-pinned"},
                "current": {"version": "1.1.0", "commit": SHA_B, "path": "snapshots/skills-current"},
            }
        },
    }
    return manifest, portfolio


def test_accepts_owner_confirmed_manifest(tmp_path):
    manifest, portfolio = base_documents(tmp_path)
    assert validate(manifest, portfolio, tmp_path / "pins.yaml") == []


def test_rejects_unconfirmed_owner_surface(tmp_path):
    manifest, portfolio = base_documents(tmp_path)
    manifest["catalogs"]["urn:opendea:catalog:skills"]["owner_confirmation"]["status"] = "pending"
    errors = validate(manifest, portfolio, tmp_path / "pins.yaml")
    assert any("must be 'confirmed'" in error for error in errors)


def test_rejects_repository_not_matching_portfolio(tmp_path):
    manifest, portfolio = base_documents(tmp_path)
    manifest["catalogs"]["urn:opendea:catalog:skills"]["repository"] = "technehub-labs/dea-catalog-actors"
    errors = validate(manifest, portfolio, tmp_path / "pins.yaml")
    assert any("must match portfolio ownership" in error for error in errors)


def test_rejects_mutable_or_invalid_commit_and_unsafe_path(tmp_path):
    manifest, portfolio = base_documents(tmp_path)
    item = manifest["catalogs"]["urn:opendea:catalog:skills"]["pinned"]
    item["commit"] = "main"
    item["path"] = "../outside"
    errors = validate(manifest, portfolio, tmp_path / "pins.yaml")
    assert any("full 40-character Git SHA" in error for error in errors)
    assert any("must not be absolute or traverse" in error for error in errors)


def test_rejects_duplicate_snapshot_paths(tmp_path):
    manifest, portfolio = base_documents(tmp_path)
    manifest["catalogs"]["urn:opendea:catalog:skills"]["current"]["path"] = "snapshots/skills-pinned"
    errors = validate(manifest, portfolio, tmp_path / "pins.yaml")
    assert any("also used by" in error for error in errors)


def test_rejects_unknown_catalog_identity(tmp_path):
    manifest, portfolio = base_documents(tmp_path)
    manifest["catalogs"]["urn:opendea:catalog:unknown"] = manifest["catalogs"].pop("urn:opendea:catalog:skills")
    errors = validate(manifest, portfolio, tmp_path / "pins.yaml")
    assert any("not present in the portfolio register" in error for error in errors)
