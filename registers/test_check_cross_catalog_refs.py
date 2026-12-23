"""Offline unit tests for CR-024 historical/current reference validation."""
import subprocess
from pathlib import Path
import yaml
from check_cross_catalog_refs import validate, source_refs, index, approval_pair_status

def snapshot(path, lifecycle="active", entity="skills:skill-demo", admission_state=None):
    path.mkdir(parents=True)
    row = {"id": entity, "lifecycle_status": lifecycle}
    if admission_state is not None:
        row["state"] = admission_state
    (path/"CATALOG.yaml").write_text(yaml.safe_dump({"catalog":{"status":"active","entities":[row]}}))
    subprocess.run(["git","init","-q",str(path)],check=True)
    subprocess.run(["git","-C",str(path),"config","user.email","test@example.invalid"],check=True)
    subprocess.run(["git","-C",str(path),"config","user.name","Test"],check=True)
    subprocess.run(["git","-C",str(path),"add","."],check=True)
    subprocess.run(["git","-C",str(path),"commit","-qm","snapshot"],check=True)
    return subprocess.check_output(["git","-C",str(path),"rev-parse","HEAD"],text=True).strip()

def setup(tmp_path,pin_state="active",current_state="active",referenceable_lifecycle_values=None):
    pin=tmp_path/"pin"; cur=tmp_path/"current"
    ps=snapshot(pin,pin_state); cs=snapshot(cur,current_state)
    portfolio={"catalogs":[{"repo":"dea-catalog-skills","catalog_id":"urn:opendea:catalog:skills"}]}
    manifest={"catalogs":{"urn:opendea:catalog:skills":{"repository":"technehub-labs/dea-catalog-skills",
        "pinned":{"version":"1.0.0","commit":ps,"path":str(pin)},
        "current":{"version":"2.0.0","commit":cs,"path":str(cur)}}}}
    if referenceable_lifecycle_values is not None:
        manifest["catalogs"]["urn:opendea:catalog:skills"]["referenceable_lifecycle_values"] = referenceable_lifecycle_values
    consumer=tmp_path/"consumer"; consumer.mkdir()
    return portfolio,manifest,consumer

def block():
    return {"catalog":"urn:opendea:catalog:skills","pinned_version":"1.0.0",
        "entity_id":"skills:skill-demo","lifecycle_status":"active","role":"skill"}

def run(tmp_path,b,pin_state="active",current_state="active",referenceable_lifecycle_values=None):
    portfolio,manifest,consumer=setup(tmp_path,pin_state,current_state,referenceable_lifecycle_values)
    (consumer/"artifact.yaml").write_text(yaml.safe_dump({"dependency":{"catalog_ref":b}}))
    mp=tmp_path/"pins.yaml"; mp.write_text(yaml.safe_dump(manifest))
    return validate(portfolio,manifest,consumer,mp)

def test_valid_reference_resolves(tmp_path):
    r=run(tmp_path,block()); assert r["summary"]["errors"]==0
    assert r["references"][0]["historical_resolution"]=="resolved"
    ref=r["references"][0]
    assert ref["pinned_authoritative_state"]=="active"
    assert ref["current_authoritative_state"]=="active"
    assert ref["current_version"]=="2.0.0"
    assert ref["pin_drift"] is True

def test_current_retirement_is_revalidation_not_historical_failure(tmp_path):
    r=run(tmp_path,block(),current_state="retired")
    assert r["summary"]["errors"]==0
    assert any(x["rule"]=="XREF-002" and x["severity"]=="warning" for x in r["findings"])
    assert r["references"][0]["rooted_identity_preserved"] is True
    assert r["references"][0]["current_authoritative_state"]=="retired"
    assert r["references"][0]["current_state_source"]=="lifecycle_status"

def test_non_active_pinned_target_fails(tmp_path):
    b=block(); b["lifecycle_status"]="candidate"
    r=run(tmp_path,b,pin_state="candidate")
    assert r["summary"]["errors"]>0 and any(x["rule"]=="XREF-003" for x in r["findings"])

def test_extra_key_rejected(tmp_path):
    b={**block(),"repository":"not-allowed"}
    r=run(tmp_path,b); assert any("exactly five keys" in x["message"] for x in r["findings"])

def test_invalid_role_rejected(tmp_path):
    b=block(); b["role"]="consumer"
    r=run(tmp_path,b); assert any("Unrecognised role" in x["message"] for x in r["findings"])

def test_version_must_match_manifest(tmp_path):
    b=block(); b["pinned_version"]="9.9.9"
    r=run(tmp_path,b); assert any("pinned_version differs" in x["message"] for x in r["findings"])

def test_dangling_target_at_pin_is_xref_001(tmp_path):
    b=block(); b["entity_id"]="skills:missing"
    r=run(tmp_path,b); assert any(x["rule"]=="XREF-001" for x in r["findings"])

def test_pin_drift_is_warning_and_preserves_identity(tmp_path):
    r=run(tmp_path,block())
    assert any(x["rule"]=="XREF-004" for x in r["findings"])
    assert r["references"][0]["rooted_identity_preserved"] is True

def test_authoritative_admission_state_takes_precedence_over_record_lifecycle(tmp_path):
    pin=tmp_path/"pin"; cur=tmp_path/"current"
    ps=snapshot(pin,"candidate",admission_state="canonical")
    cs=snapshot(cur,"candidate",admission_state="canonical")
    portfolio={"catalogs":[{"repo":"dea-catalog-skills","catalog_id":"urn:opendea:catalog:skills"}]}
    manifest={"catalogs":{"urn:opendea:catalog:skills":{"repository":"technehub-labs/dea-catalog-skills",
        "pinned":{"version":"1.0.0","commit":ps,"path":str(pin)},
        "current":{"version":"1.0.0","commit":cs,"path":str(cur)}}}}
    consumer=tmp_path/"consumer"; consumer.mkdir()
    b=block(); b["lifecycle_status"]="canonical"
    (consumer/"artifact.yaml").write_text(yaml.safe_dump({"catalog_ref":b}))
    mp=tmp_path/"pins.yaml"; mp.write_text(yaml.safe_dump(manifest))
    report=validate(portfolio,manifest,consumer,mp)
    assert report["summary"]["errors"]==0


def bespoke_snapshot(path, lifecycle="canonical"):
    path.mkdir(parents=True)
    (path/"indexes").mkdir()
    (path/"indexes"/"catalog-index.yaml").write_text(yaml.safe_dump({
        "registry": {"records": [{"key": "skills:skill-demo", "admission": lifecycle, "lifecycle": "candidate"}]}
    }))
    subprocess.run(["git","init","-q",str(path)],check=True)
    subprocess.run(["git","-C",str(path),"config","user.email","test@example.invalid"],check=True)
    subprocess.run(["git","-C",str(path),"config","user.name","Test"],check=True)
    subprocess.run(["git","-C",str(path),"add","."],check=True)
    subprocess.run(["git","-C",str(path),"commit","-qm","bespoke snapshot"],check=True)
    return subprocess.check_output(["git","-C",str(path),"rev-parse","HEAD"],text=True).strip()

def test_bespoke_declaration_adapter_resolves_custom_index_and_fields(tmp_path):
    pin=tmp_path/"pin"; cur=tmp_path/"current"
    ps=bespoke_snapshot(pin); cs=bespoke_snapshot(cur)
    portfolio={"catalogs":[{"repo":"dea-catalog-skills","catalog_id":"urn:opendea:catalog:skills"}]}
    declaration={"path":"indexes/catalog-index.yaml","entities_path":"registry.records",
                 "id_field":"key","lifecycle_field":"lifecycle","admission_field":"admission"}
    manifest={"catalogs":{"urn:opendea:catalog:skills":{"repository":"technehub-labs/dea-catalog-skills",
        "declaration":declaration,
        "pinned":{"version":"1.0.0","commit":ps,"path":str(pin)},
        "current":{"version":"1.0.0","commit":cs,"path":str(cur)}}}}
    consumer=tmp_path/"consumer"; consumer.mkdir()
    b=block(); b["lifecycle_status"]="canonical"
    (consumer/"artifact.yaml").write_text(yaml.safe_dump({"catalog_ref":b}))
    mp=tmp_path/"pins.yaml"; mp.write_text(yaml.safe_dump(manifest))
    report=validate(portfolio,manifest,consumer,mp)
    assert report["summary"]["errors"]==0
    assert report["references"][0]["historical_resolution"]=="resolved"
    assert report["references"][0]["pinned_state_source"]=="admission"
    assert report["references"][0]["current_state_source"]=="admission"
    assert report["references"][0]["pinned_authoritative_state"]=="canonical"
    assert report["references"][0]["current_authoritative_state"]=="canonical"

def test_source_scan_supports_exact_and_glob_exclusions(tmp_path):
    (tmp_path/"artifact.yaml").write_text(yaml.safe_dump({"catalog_ref":block()}))
    (tmp_path/"examples").mkdir()
    (tmp_path/"examples"/"fixture.yaml").write_text(yaml.safe_dump({"catalog_ref":{"invalid":"fixture"}}))
    (tmp_path/"generated").mkdir()
    (tmp_path/"generated"/"index.yaml").write_text(yaml.safe_dump({"catalog_ref":{"invalid":"generated"}}))
    refs=list(source_refs(tmp_path,{"exclude_paths":["artifact.yaml"],"exclude_globs":["examples/*.yaml"]}))
    assert refs==[]

def test_source_scan_rejects_exclusion_path_escape(tmp_path):
    (tmp_path/"artifact.yaml").write_text("catalog_ref: {}")
    try:
        list(source_refs(tmp_path,{"exclude_paths":["../outside.yaml"]}))
    except ValueError as exc:
        assert "stay within consumer root" in str(exc)
    else:
        raise AssertionError("path traversal exclusion was accepted")


def test_paths_glob_adapter_combines_domain_indexes(tmp_path):
    for domain, entity_id in [("network", "dea:component-network"), ("data", "dea:component-data")]:
        folder=tmp_path/"entities"/"v1-alpha"/"components"/domain
        folder.mkdir(parents=True)
        (folder/"index.yaml").write_text(yaml.safe_dump({
            "components": [{"id": entity_id, "status": "active"}]
        }))
    rows, meta=index(tmp_path, {
        "paths_glob":"entities/v1-alpha/components/*/index.yaml",
        "entities_path":"components",
        "id_field":"id",
        "lifecycle_field":"status"
    })
    assert set(rows)=={"dea:component-network","dea:component-data"}
    assert all(row["_xref_lifecycle"]=="active" for row in rows.values())
    assert len(meta["declaration_files"])==2

def test_records_glob_adapter_reads_nested_lifecycle(tmp_path):
    folder=tmp_path/"entities"/"concepts"
    folder.mkdir(parents=True)
    (folder/"one.yaml").write_text(yaml.safe_dump({
        "id":"dea:concept-one","lifecycle":{"status":"active"}
    }))
    (folder/"two.yaml").write_text(yaml.safe_dump({
        "id":"dea:concept-two","lifecycle":{"status":"deprecated"}
    }))
    rows, meta=index(tmp_path, {
        "records_glob":"entities/concepts/*.yaml",
        "id_field":"id",
        "lifecycle_field":"lifecycle.status"
    })
    assert rows["dea:concept-one"]["_xref_lifecycle"]=="active"
    assert rows["dea:concept-two"]["_xref_lifecycle"]=="deprecated"
    assert meta["selector"]=="records_glob"

def test_declaration_adapter_rejects_duplicate_ids_across_files(tmp_path):
    folder=tmp_path/"indexes"
    folder.mkdir()
    for name in ("a.yaml","b.yaml"):
        (folder/name).write_text(yaml.safe_dump({"items":[{"id":"dea:duplicate","status":"active"}]}))
    try:
        index(tmp_path, {"paths_glob":"indexes/*.yaml","entities_path":"items",
                         "id_field":"id","lifecycle_field":"status"})
    except ValueError as exc:
        assert "duplicate entity id" in str(exc)
    else:
        raise AssertionError("duplicate entity id was accepted")

def test_declaration_adapter_rejects_glob_path_escape(tmp_path):
    try:
        index(tmp_path, {"records_glob":"../outside/*.yaml"})
    except ValueError as exc:
        assert "stay within snapshot root" in str(exc)
    else:
        raise AssertionError("declaration glob path traversal was accepted")


def test_integration_interface_lifecycle_approval_matrix():
    valid = [
        ("proposed", "proposed", False),
        ("proposed", "under_review", False),
        ("planned", "approved", False),
        ("active", "approved", True),
        ("deprecated", "approved", False),
        ("retired", "approved", False),
    ]
    for lifecycle, approval, production in valid:
        conformant, referenceable, error = approval_pair_status(lifecycle, approval)
        assert conformant is True, error
        assert referenceable is production
        assert error is None

    invalid = [
        ("proposed", "approved"),
        ("planned", "proposed"),
        ("planned", "under_review"),
        ("active", "proposed"),
        ("active", "under_review"),
        ("deprecated", "proposed"),
        ("deprecated", "under_review"),
        ("retired", "proposed"),
        ("retired", "under_review"),
        ("unknown-lifecycle", "approved"),
        ("active", "pending"),
        ("active", None),
    ]
    for lifecycle, approval in invalid:
        conformant, referenceable, error = approval_pair_status(lifecycle, approval)
        assert conformant is False
        assert referenceable is False
        assert error


def test_records_glob_adapter_preserves_lifecycle_and_separate_approval(tmp_path):
    folder = tmp_path / "entities" / "v1-alpha" / "interfaces" / "northbound" / "customer-api"
    folder.mkdir(parents=True)
    (folder / "interface.yaml").write_text(yaml.safe_dump({
        "id": "dea:integration-interface-customer-api",
        "lifecycle_status": "active",
        "governance": {"approval_status": "approved"},
    }))
    rows, meta = index(tmp_path, {
        "records_glob": "entities/v1-alpha/interfaces/*/*/interface.yaml",
        "id_field": "id",
        "lifecycle_field": "lifecycle_status",
        "admission_field": None,
        "approval_field": "governance.approval_status",
    })
    row = rows["dea:integration-interface-customer-api"]
    assert row["_xref_lifecycle"] == "active"
    assert row["_xref_approval"] == "approved"
    assert row["_xref_approval_configured"] is True
    assert row["_xref_state_source"] == "lifecycle_status"
    assert row["_xref_approval_source"] == "governance.approval_status"
    assert meta["selector"] == "records_glob"


def interface_snapshot(path, lifecycle, approval):
    record_dir = path / "entities" / "v1-alpha" / "interfaces" / "northbound" / "customer-api"
    record_dir.mkdir(parents=True)
    (record_dir / "interface.yaml").write_text(yaml.safe_dump({
        "id": "dea:integration-interface-customer-api",
        "lifecycle_status": lifecycle,
        "governance": {"approval_status": approval},
    }))
    subprocess.run(["git", "init", "-q", str(path)], check=True)
    subprocess.run(["git", "-C", str(path), "config", "user.email", "test@example.invalid"], check=True)
    subprocess.run(["git", "-C", str(path), "config", "user.name", "Test"], check=True)
    subprocess.run(["git", "-C", str(path), "add", "."], check=True)
    subprocess.run(["git", "-C", str(path), "commit", "-qm", "interface snapshot"], check=True)
    return subprocess.check_output(["git", "-C", str(path), "rev-parse", "HEAD"], text=True).strip()


def validate_interface_pair(tmp_path, pinned_lifecycle, pinned_approval, current_lifecycle, current_approval):
    pin = tmp_path / "pin"
    current = tmp_path / "current"
    pin_sha = interface_snapshot(pin, pinned_lifecycle, pinned_approval)
    current_sha = interface_snapshot(current, current_lifecycle, current_approval)
    catalog_id = "urn:opendea:catalog:integration-interfaces"
    portfolio = {"catalogs": [{
        "repo": "dea-catalog-integration-interfaces",
        "catalog_id": catalog_id,
    }]}
    declaration = {
        "records_glob": "entities/v1-alpha/interfaces/*/*/interface.yaml",
        "id_field": "id",
        "lifecycle_field": "lifecycle_status",
        "admission_field": None,
        "approval_field": "governance.approval_status",
    }
    manifest = {"catalogs": {catalog_id: {
        "repository": "technehub-labs/dea-catalog-integration-interfaces",
        "declaration": declaration,
        "pinned": {"version": "test-pin", "commit": pin_sha, "path": str(pin)},
        "current": {"version": "test-current", "commit": current_sha, "path": str(current)},
    }}}
    consumer = tmp_path / "consumer"
    consumer.mkdir()
    ref = {
        "catalog": catalog_id,
        "pinned_version": "test-pin",
        "entity_id": "dea:integration-interface-customer-api",
        "lifecycle_status": pinned_lifecycle,
        "role": "interface",
    }
    (consumer / "artifact.yaml").write_text(yaml.safe_dump({"dependency": {"catalog_ref": ref}}))
    manifest_path = tmp_path / "pins.yaml"
    manifest_path.write_text(yaml.safe_dump(manifest))
    return validate(portfolio, manifest, consumer, manifest_path)


def test_integration_interface_historical_resolution_survives_current_deprecation(tmp_path):
    report = validate_interface_pair(tmp_path, "active", "approved", "deprecated", "approved")
    assert report["references"][0]["historical_resolution"] == "resolved"
    assert report["references"][0]["rooted_identity_preserved"] is True
    assert report["references"][0]["pinned_authoritative_state"] == "active"
    assert report["references"][0]["pinned_approval_status"] == "approved"
    assert report["references"][0]["current_authoritative_state"] == "deprecated"
    assert report["references"][0]["current_approval_status"] == "approved"
    assert report["references"][0]["revalidation_required"] is True
    assert any(item["rule"] == "XREF-002" and item["severity"] == "warning" for item in report["findings"])
    assert report["summary"]["errors"] == 0


def test_integration_interface_incompatible_pinned_pair_fails(tmp_path):
    report = validate_interface_pair(tmp_path, "active", "under_review", "active", "approved")
    assert report["summary"]["errors"] > 0
    assert any(item["rule"] == "XREF-003" and item["severity"] == "error" for item in report["findings"])


def iss_snapshot(path, lifecycle, approval):
    record_dir = path / "entities" / "v1-alpha" / "services" / "platform" / "identity"
    record_dir.mkdir(parents=True)
    (record_dir / "service.yaml").write_text(yaml.safe_dump({
        "id": "dea:information-system-service-identity",
        "lifecycle_status": lifecycle,
        "governance": {"approval_status": approval},
    }))
    subprocess.run(["git", "init", "-q", str(path)], check=True)
    subprocess.run(["git", "-C", str(path), "config", "user.email", "test@example.invalid"], check=True)
    subprocess.run(["git", "-C", str(path), "config", "user.name", "Test"], check=True)
    subprocess.run(["git", "-C", str(path), "add", "."], check=True)
    subprocess.run(["git", "-C", str(path), "commit", "-qm", "ISS snapshot"], check=True)
    return subprocess.check_output(["git", "-C", str(path), "rev-parse", "HEAD"], text=True).strip()


def validate_iss_pair(tmp_path, pinned_lifecycle, pinned_approval, current_lifecycle, current_approval):
    pin = tmp_path / "pin"
    current = tmp_path / "current"
    pin_sha = iss_snapshot(pin, pinned_lifecycle, pinned_approval)
    current_sha = iss_snapshot(current, current_lifecycle, current_approval)
    catalog_id = "urn:opendea:catalog:information-system-services"
    portfolio = {"catalogs": [{
        "repo": "dea-catalog-information-system-services",
        "catalog_id": catalog_id,
    }]}
    declaration = {
        "records_glob": "entities/v1-alpha/services/*/*/service.yaml",
        "id_field": "id",
        "lifecycle_field": "lifecycle_status",
        "admission_field": None,
        "approval_field": "governance.approval_status",
    }
    manifest = {"catalogs": {catalog_id: {
        "repository": "technehub-labs/dea-catalog-information-system-services",
        "declaration": declaration,
        "pinned": {"version": "test-pin", "commit": pin_sha, "path": str(pin)},
        "current": {"version": "test-current", "commit": current_sha, "path": str(current)},
    }}}
    consumer = tmp_path / "consumer"
    consumer.mkdir()
    ref = {
        "catalog": catalog_id,
        "pinned_version": "test-pin",
        "entity_id": "dea:information-system-service-identity",
        "lifecycle_status": pinned_lifecycle,
        "role": "information",
    }
    (consumer / "artifact.yaml").write_text(yaml.safe_dump({"dependency": {"catalog_ref": ref}}))
    manifest_path = tmp_path / "pins.yaml"
    manifest_path.write_text(yaml.safe_dump(manifest))
    return validate(portfolio, manifest, consumer, manifest_path)


def test_iss_adapter_keeps_lifecycle_and_approval_separate():
    declaration = {
        "records_glob": "entities/v1-alpha/services/*/*/service.yaml",
        "id_field": "id",
        "lifecycle_field": "lifecycle_status",
        "admission_field": None,
        "approval_field": "governance.approval_status",
    }
    assert declaration["lifecycle_field"] != declaration["approval_field"]
    assert declaration["admission_field"] is None


def test_iss_active_approved_reference_is_admissible(tmp_path):
    report = validate_iss_pair(tmp_path, "active", "approved", "active", "approved")
    ref = report["references"][0]
    assert report["summary"]["errors"] == 0
    assert ref["historical_resolution"] == "resolved"
    assert ref["pinned_authoritative_state"] == "active"
    assert ref["pinned_approval_status"] == "approved"
    assert ref["current_authoritative_state"] == "active"
    assert ref["current_approval_status"] == "approved"
    assert ref["pinned_state_source"] == "lifecycle_status"
    assert ref["pinned_approval_source"] == "governance.approval_status"


def test_iss_active_but_unapproved_reference_fails(tmp_path):
    report = validate_iss_pair(tmp_path, "active", "proposed", "active", "approved")
    assert report["summary"]["errors"] > 0
    assert any(item["rule"] == "XREF-003" and item["severity"] == "error" for item in report["findings"])


def test_iss_approved_but_deprecated_reference_fails_new_adoption(tmp_path):
    report = validate_iss_pair(tmp_path, "deprecated", "approved", "deprecated", "approved")
    assert report["summary"]["errors"] > 0
    assert any(item["rule"] == "XREF-002" and item["severity"] == "error" for item in report["findings"])


def test_iss_current_approval_change_requires_revalidation_not_identity_invalidation(tmp_path):
    report = validate_iss_pair(tmp_path, "active", "approved", "active", "under_review")
    ref = report["references"][0]
    assert ref["historical_resolution"] == "resolved"
    assert ref["rooted_identity_preserved"] is True
    assert ref["revalidation_required"] is True
    assert ref["pinned_approval_status"] == "approved"
    assert ref["current_approval_status"] == "under_review"
    assert any(item["rule"] == "XREF-003" and item["severity"] == "warning" for item in report["findings"])
    assert report["summary"]["errors"] == 0


def test_paths_from_root_index_uses_only_enumerated_domain_indexes(tmp_path):
    base = tmp_path / "entities" / "v1-alpha"
    (base / "domains" / "identity").mkdir(parents=True)
    (base / "domains" / "payments").mkdir(parents=True)
    (base / "domains" / "unlisted").mkdir(parents=True)
    (base / "index.yaml").write_text(yaml.safe_dump({
        "version": "1.3",
        "domains": [
            {"code": "ISF-01", "index": "domains/identity/index.yaml"},
            {"code": "ISF-02", "index": "domains/payments/index.yaml"},
        ],
    }))
    (base / "domains" / "identity" / "index.yaml").write_text(yaml.safe_dump({
        "functions": [{"id": "dea:isf-identity", "lifecycle_status": "planned"}]
    }))
    (base / "domains" / "payments" / "index.yaml").write_text(yaml.safe_dump({
        "functions": [{"id": "dea:isf-payments", "lifecycle_status": "active"}]
    }))
    (base / "domains" / "unlisted" / "index.yaml").write_text(yaml.safe_dump({
        "functions": [{"id": "dea:isf-unlisted", "lifecycle_status": "active"}]
    }))
    rows, meta = index(tmp_path, {
        "paths_from_index": "entities/v1-alpha/index.yaml",
        "index_entries_path": "domains",
        "index_file_field": "index",
        "entities_path": "functions",
        "id_field": "id",
        "lifecycle_field": "lifecycle_status",
        "admission_field": None,
    })
    assert set(rows) == {"dea:isf-identity", "dea:isf-payments"}
    assert "dea:isf-unlisted" not in rows
    assert meta["index_manifest"] == "entities/v1-alpha/index.yaml"
    assert len(meta["declaration_files"]) == 2


def test_paths_from_root_index_rejects_escaping_domain_path(tmp_path):
    base = tmp_path / "entities" / "v1-alpha"
    base.mkdir(parents=True)
    (base / "index.yaml").write_text(yaml.safe_dump({"domains": [{"index": "../../outside/index.yaml"}]}))
    try:
        index(tmp_path, {
            "paths_from_index": "entities/v1-alpha/index.yaml",
            "index_entries_path": "domains",
            "index_file_field": "index",
            "entities_path": "functions",
            "id_field": "id",
            "lifecycle_field": "lifecycle_status",
            "admission_field": None,
        })
    except ValueError as exc:
        assert "must stay within snapshot root" in str(exc)
    else:
        raise AssertionError("escaping root-index path was accepted")


def test_paths_from_root_index_rejects_duplicate_domain_path(tmp_path):
    base = tmp_path / "entities" / "v1-alpha"
    (base / "domains" / "identity").mkdir(parents=True)
    (base / "index.yaml").write_text(yaml.safe_dump({"domains": [
        {"index": "domains/identity/index.yaml"}, {"index": "domains/identity/index.yaml"}]}))
    (base / "domains" / "identity" / "index.yaml").write_text(yaml.safe_dump({
        "functions": [{"id": "dea:isf-identity", "lifecycle_status": "planned"}]}))
    try:
        index(tmp_path, {
            "paths_from_index": "entities/v1-alpha/index.yaml",
            "entities_path": "functions", "id_field": "id",
            "lifecycle_field": "lifecycle_status", "admission_field": None})
    except ValueError as exc:
        assert "duplicate declaration index entry" in str(exc)
    else:
        raise AssertionError("duplicate root-index entry was accepted")


def test_owner_confirmed_admitted_lifecycle_is_production_referenceable(tmp_path):
    b = block()
    b["lifecycle_status"] = "admitted"
    report = run(tmp_path, b, pin_state="admitted", current_state="admitted", referenceable_lifecycle_values=["admitted"])
    assert report["summary"]["errors"] == 0
    assert report["references"][0]["pinned_authoritative_state"] == "admitted"
    assert report["references"][0]["current_authoritative_state"] == "admitted"


def test_candidate_lifecycle_is_not_production_referenceable(tmp_path):
    b = block()
    b["lifecycle_status"] = "candidate"
    report = run(tmp_path, b, pin_state="candidate", current_state="candidate", referenceable_lifecycle_values=["admitted"])
    assert report["summary"]["errors"] > 0
    assert any(x["rule"] == "XREF-003" for x in report["findings"])
