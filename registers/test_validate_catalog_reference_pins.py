from pathlib import Path

from registers.validate_catalog_reference_pins import validate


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
    adoption = {"catalogs": [{
        "catalog_id": "urn:opendea:catalog:skills",
        "repository": "technehub-labs/dea-catalog-skills",
        "adoption_state": "owner_confirmed",
        "owner_evidence": {
            "confirmed_by": "catalog-steward",
            "confirmed_at": "2026-12-23",
            "evidence": "https://github.com/technehub-labs/dea-catalog-skills/issues/12",
        },
        "confirmed_declaration": {},
        "pin": {
            "pinned_version": "1.0.0",
            "pinned_commit": SHA_A,
            "current_version": "1.1.0",
            "current_commit": SHA_B,
        },
    }]}
    return manifest, portfolio, adoption


def test_accepts_owner_confirmed_manifest(tmp_path):
    manifest, portfolio, adoption = base_documents(tmp_path)
    assert validate(manifest, portfolio, tmp_path / "pins.yaml", adoption) == []


def test_rejects_unconfirmed_owner_surface(tmp_path):
    manifest, portfolio, adoption = base_documents(tmp_path)
    manifest["catalogs"]["urn:opendea:catalog:skills"]["owner_confirmation"]["status"] = "pending"
    errors = validate(manifest, portfolio, tmp_path / "pins.yaml", adoption)
    assert any("must be 'confirmed'" in error for error in errors)


def test_rejects_repository_not_matching_portfolio(tmp_path):
    manifest, portfolio, adoption = base_documents(tmp_path)
    manifest["catalogs"]["urn:opendea:catalog:skills"]["repository"] = "technehub-labs/dea-catalog-actors"
    errors = validate(manifest, portfolio, tmp_path / "pins.yaml", adoption)
    assert any("must match portfolio ownership" in error for error in errors)


def test_rejects_mutable_or_invalid_commit_and_unsafe_path(tmp_path):
    manifest, portfolio, adoption = base_documents(tmp_path)
    item = manifest["catalogs"]["urn:opendea:catalog:skills"]["pinned"]
    item["commit"] = "main"
    item["path"] = "../outside"
    errors = validate(manifest, portfolio, tmp_path / "pins.yaml", adoption)
    assert any("full 40-character Git SHA" in error for error in errors)
    assert any("must not be absolute or traverse" in error for error in errors)


def test_rejects_duplicate_snapshot_paths(tmp_path):
    manifest, portfolio, adoption = base_documents(tmp_path)
    manifest["catalogs"]["urn:opendea:catalog:skills"]["current"]["path"] = "snapshots/skills-pinned"
    errors = validate(manifest, portfolio, tmp_path / "pins.yaml", adoption)
    assert any("also used by" in error for error in errors)


def test_rejects_unknown_catalog_identity(tmp_path):
    manifest, portfolio, adoption = base_documents(tmp_path)
    manifest["catalogs"]["urn:opendea:catalog:unknown"] = manifest["catalogs"].pop("urn:opendea:catalog:skills")
    errors = validate(manifest, portfolio, tmp_path / "pins.yaml", adoption)
    assert any("not present in the portfolio register" in error for error in errors)


def test_rejects_catalogue_not_enrolled_in_adoption_register(tmp_path):
    manifest, portfolio, adoption = base_documents(tmp_path)
    adoption["catalogs"] = []
    errors = validate(manifest, portfolio, tmp_path / "pins.yaml", adoption)
    assert any("not enrolled in the central adoption register" in error for error in errors)


def test_rejects_pending_central_adoption(tmp_path):
    manifest, portfolio, adoption = base_documents(tmp_path)
    adoption["catalogs"][0]["adoption_state"] = "awaiting_owner_confirmation"
    errors = validate(manifest, portfolio, tmp_path / "pins.yaml", adoption)
    assert any("must be 'owner_confirmed'" in error for error in errors)


def test_rejects_pin_drift_from_central_adoption_register(tmp_path):
    manifest, portfolio, adoption = base_documents(tmp_path)
    adoption["catalogs"][0]["pin"]["pinned_commit"] = "c" * 40
    errors = validate(manifest, portfolio, tmp_path / "pins.yaml", adoption)
    assert any("does not match the central approved pin" in error for error in errors)


def test_rejects_manifest_owner_evidence_not_matching_central_register(tmp_path):
    manifest, portfolio, adoption = base_documents(tmp_path)
    manifest["catalogs"]["urn:opendea:catalog:skills"]["owner_confirmation"]["confirmed_by"] = "different-steward"
    errors = validate(manifest, portfolio, tmp_path / "pins.yaml", adoption)
    assert any("does not match central owner evidence" in error for error in errors)



def test_accepts_root_index_declaration_adapter_when_owner_confirmed(tmp_path):
    manifest, portfolio, adoption = base_documents(tmp_path)
    declaration = {
        "paths_from_index": "entities/v1-alpha/index.yaml",
        "index_entries_path": "domains",
        "index_file_field": "index",
        "entities_path": "functions",
        "id_field": "id",
        "lifecycle_field": "lifecycle_status",
        "admission_field": None,
    }
    spec = manifest["catalogs"]["urn:opendea:catalog:skills"]
    spec["declaration"] = declaration
    adoption["catalogs"][0]["confirmed_declaration"] = declaration
    assert validate(manifest, portfolio, tmp_path / "pins.yaml", adoption) == []


def test_rejects_root_index_declaration_path_traversal(tmp_path):
    manifest, portfolio, adoption = base_documents(tmp_path)
    declaration = {
        "paths_from_index": "../outside/index.yaml",
        "index_entries_path": "domains",
        "index_file_field": "index",
        "entities_path": "functions",
        "id_field": "id",
        "lifecycle_field": "lifecycle_status",
        "admission_field": None,
    }
    spec = manifest["catalogs"]["urn:opendea:catalog:skills"]
    spec["declaration"] = declaration
    adoption["catalogs"][0]["confirmed_declaration"] = declaration
    errors = validate(manifest, portfolio, tmp_path / "pins.yaml", adoption)
    assert any("paths_from_index must stay within the snapshot" in error for error in errors)
