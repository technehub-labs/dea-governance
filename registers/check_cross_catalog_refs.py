#!/usr/bin/env python3
"""Offline CR-024 validator. Historical and current catalog snapshots are distinct.

Every snapshot path must be a Git checkout whose HEAD equals its declared
40-character commit SHA. No network access or runtime catalog resolution occurs.
"""
from __future__ import annotations
import argparse, json, re, subprocess
from pathlib import Path, PurePosixPath
from typing import Any
import yaml

ROOT = Path(__file__).resolve().parent.parent
KEYS = {"catalog", "pinned_version", "entity_id", "lifecycle_status", "role"}
ROLES = {"skill","capability","process","data","information","interface","component","guardrail","model","assessment"}
PRODUCTION = {"active","canonical"}
RETIRED = {"retired","deprecated","prohibited","withdrawn"}
COMMIT = re.compile(r"^[0-9a-f]{40}$")
EXCLUDED = {".git",".github","__pycache__","research","generated","build","dist"}

def production_lifecycle_values(spec: dict):
    """Return standard and owner-approved catalogue lifecycle values."""
    values = set(PRODUCTION)
    extra = spec.get("referenceable_lifecycle_values", [])
    if not isinstance(extra, list) or any(not isinstance(value, str) or not value.strip() for value in extra):
        raise ValueError("referenceable_lifecycle_values must be a list of non-empty strings")
    values.update(value.strip().lower() for value in extra)
    return values


def approval_pair_status(lifecycle: str, approval: str | None):
    """Return (conformant, production_referenceable, explanation).

    Lifecycle and approval are independent controls. Only the explicitly
    permitted lifecycle/approval pairs conform; only active/approved permits
    new production references.
    """
    lifecycle = str(lifecycle or "").strip().lower()
    approval = str(approval or "").strip().lower()
    allowed = {
        "proposed": {"proposed", "under_review"},
        "planned": {"approved"},
        "active": {"approved"},
        "deprecated": {"approved"},
        "retired": {"approved"},
    }
    expected = allowed.get(lifecycle)
    if expected is None:
        return False, False, f"unsupported lifecycle status '{lifecycle}'"
    if approval not in expected:
        choices = ", ".join(sorted(expected))
        return False, False, (
            f"approval status '{approval or 'missing'}' is incompatible "
            f"with lifecycle '{lifecycle}' (expected: {choices})"
        )
    return True, lifecycle == "active" and approval == "approved", None

def read_yaml(path: Path):
    with path.open(encoding="utf-8") as f: return yaml.safe_load(f)

def snapshot(spec: dict, base: Path, label: str):
    if not isinstance(spec, dict): return None, f"{label}: missing snapshot declaration"
    sha = str(spec.get("commit","")).lower()
    if not COMMIT.fullmatch(sha): return None, f"{label}: commit must be a full 40-character SHA"
    raw = spec.get("path")
    if not isinstance(raw,str) or not raw: return None, f"{label}: path is required"
    path = Path(raw) if Path(raw).is_absolute() else base / raw
    path = path.resolve()
    if not path.is_dir(): return None, f"{label}: snapshot directory not found: {raw}"
    try:
        actual = subprocess.check_output(["git","-C",str(path),"rev-parse","HEAD"],text=True).strip()
    except (OSError,subprocess.CalledProcessError): return None, f"{label}: path is not a Git checkout"
    if actual != sha: return None, f"{label}: checkout HEAD {actual} differs from declared {sha}"
    return path, None

def nested_value(doc: Any, dotted: str):
    value = doc
    for part in dotted.split(".") if dotted else []:
        if not isinstance(value, dict) or part not in value:
            raise ValueError(f"declaration path '{dotted}' does not exist")
        value = value[part]
    return value

def index(path: Path, declaration: dict | None = None):
    declaration = declaration or {}
    selectors = [key for key in ("path", "paths_glob", "records_glob", "paths_from_index") if declaration.get(key)]
    if len(selectors) > 1:
        raise ValueError("declaration must select exactly one of path, paths_glob, records_glob or paths_from_index")
    selector = selectors[0] if selectors else "path"
    selector_value = declaration.get(selector, "CATALOG.yaml")
    entities_path = declaration.get("entities_path", "catalog.entities")
    id_field = declaration.get("id_field", "id")
    lifecycle_field = declaration.get("lifecycle_field", "lifecycle_status")
    admission_field = declaration.get("admission_field", "state")
    if not all(isinstance(x, str) and x.strip() for x in
               (selector_value, id_field, lifecycle_field)) or not isinstance(entities_path, str):
        raise ValueError("declaration selectors and field names must be valid strings")
    if admission_field is not None and (not isinstance(admission_field, str) or not admission_field.strip()):
        raise ValueError("admission_field must be a non-empty dotted path or null")
    root = path.resolve()
    if selector == "path":
        candidates = [(root / selector_value).resolve()]
    elif selector == "paths_from_index":
        index_rel = PurePosixPath(selector_value)
        if index_rel.is_absolute() or ".." in index_rel.parts:
            raise ValueError("declaration index path must stay within snapshot root")
        index_file = (root / selector_value).resolve()
        if not index_file.is_relative_to(root) or not index_file.is_file():
            raise ValueError(f"declaration index file not found within snapshot: {selector_value}")
        index_doc = read_yaml(index_file) or {}
        entries_path = declaration.get("index_entries_path", "domains")
        file_field = declaration.get("index_file_field", "index")
        if not isinstance(entries_path, str) or not entries_path.strip():
            raise ValueError("index_entries_path must be a non-empty dotted path")
        if not isinstance(file_field, str) or not file_field.strip():
            raise ValueError("index_file_field must be a non-empty field name")
        entries = nested_value(index_doc, entries_path)
        if not isinstance(entries, list) or not entries:
            raise ValueError(f"declaration index entries '{entries_path}' must select a non-empty list")
        candidates = []
        seen = set()
        for entry in entries:
            if not isinstance(entry, dict) or not isinstance(entry.get(file_field), str) or not entry[file_field].strip():
                raise ValueError(f"each declaration index entry must contain a non-empty '{file_field}' path")
            rel = PurePosixPath(entry[file_field])
            if rel.is_absolute() or ".." in rel.parts:
                raise ValueError("declaration index entry path must stay within snapshot root")
            candidate = (index_file.parent / entry[file_field]).resolve()
            if not candidate.is_relative_to(root):
                raise ValueError("declaration index entry escapes snapshot root")
            if candidate in seen:
                raise ValueError(f"duplicate declaration index entry: {entry[file_field]}")
            seen.add(candidate)
            candidates.append(candidate)
    else:
        pattern = PurePosixPath(selector_value)
        if pattern.is_absolute() or ".." in pattern.parts:
            raise ValueError("declaration glob must stay within snapshot root")
        candidates = sorted((p.resolve() for p in root.glob(selector_value) if p.is_file()))
    if not candidates:
        raise ValueError(f"declaration selector matched no files: {selector_value}")
    result = {}
    used = []
    for file_path in candidates:
        if not file_path.is_relative_to(root):
            raise ValueError(f"declaration file escapes snapshot root: {file_path}")
        if not file_path.is_file():
            raise ValueError(f"declaration file not found: {file_path}")
        doc = read_yaml(file_path) or {}
        if selector == "records_glob":
            rows = [doc]
        else:
            rows = nested_value(doc, entities_path)
            if not isinstance(rows, list):
                raise ValueError(f"declaration entities_path '{entities_path}' must select a list in {file_path}")
        for row in rows:
            if not isinstance(row, dict) or not isinstance(row.get(id_field), str):
                continue
            normalized = dict(row)
            lifecycle = nested_value(row, lifecycle_field)
            normalized["_xref_lifecycle"] = lifecycle
            normalized["_xref_state_source"] = lifecycle_field
            if admission_field:
                try:
                    admission = nested_value(row, admission_field)
                except ValueError:
                    admission = None
                if admission is not None:
                    normalized["_xref_lifecycle"] = admission
                    normalized["_xref_state_source"] = admission_field
            approval_field = declaration.get("approval_field")
            normalized["_xref_approval_configured"] = bool(approval_field)
            if approval_field:
                try:
                    normalized["_xref_approval"] = nested_value(row, approval_field)
                except ValueError:
                    normalized["_xref_approval"] = None
                normalized["_xref_approval_source"] = approval_field
            entity_id = row[id_field]
            if entity_id in result:
                raise ValueError(f"duplicate entity id '{entity_id}' across declaration files")
            result[entity_id] = normalized
        used.append(file_path.relative_to(root).as_posix())
    meta = {"declaration_files": used, "selector": selector,
            "entities_path": entities_path if selector != "records_glob" else None}
    if selector == "paths_from_index":
        meta["index_manifest"] = selector_value
        meta["index_entries_path"] = declaration.get("index_entries_path", "domains")
    return result, meta

def walk(value: Any, at="$"):
    if isinstance(value,dict):
        for k,v in value.items():
            p=f"{at}.{k}"
            if k=="catalog_ref": yield p,v
            yield from walk(v,p)
    elif isinstance(value,list):
        for i,v in enumerate(value): yield from walk(v,f"{at}[{i}]")

def finding(rule,severity,message,source,field,catalog=None,entity=None):
    return {"rule":rule,"severity":severity,"message":message,"source_artifact":source,
            "reference_field":field,"target_catalog":catalog,"target_entity":entity}

def source_refs(root: Path, scan: dict | None = None):
    scan = scan or {}
    if not isinstance(scan, dict):
        raise ValueError("source_scan must be a mapping")
    extensions = scan.get("extensions", [".yaml", ".yml"])
    exact = scan.get("exclude_paths", [])
    globs = scan.get("exclude_globs", [])
    if not isinstance(extensions, list) or not all(isinstance(x, str) and x.startswith(".") for x in extensions):
        raise ValueError("source_scan.extensions must be a list of dotted extensions")
    if not isinstance(exact, list) or not isinstance(globs, list) or not all(isinstance(x, str) and x for x in exact + globs):
        raise ValueError("source_scan exclusions must be lists of non-empty relative paths/globs")
    for pattern in exact + globs:
        candidate = PurePosixPath(pattern)
        if candidate.is_absolute() or ".." in candidate.parts:
            raise ValueError(f"source_scan exclusion must stay within consumer root: {pattern}")
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in set(extensions): continue
        rel=path.relative_to(root)
        rel_text=rel.as_posix()
        if path.name=="CATALOG.yaml" or any(p in EXCLUDED for p in rel.parts): continue
        if rel_text in exact or any(PurePosixPath(rel_text).match(pattern) for pattern in globs): continue
        try: doc=read_yaml(path)
        except yaml.YAMLError as e:
            yield rel.as_posix(),"$",{"__parse_error__":str(e)}; continue
        if doc is not None:
            for field,block in walk(doc): yield rel.as_posix(),field,block

def validate(portfolio, manifest, consumer: Path, manifest_path: Path):
    findings=[]; refs=[]
    rows=portfolio.get("catalogs",[])
    idmap={r["catalog_id"]:r for r in rows if isinstance(r,dict) and isinstance(r.get("catalog_id"),str)}
    if len(idmap)!=sum(1 for r in rows if isinstance(r,dict) and r.get("catalog_id")):
        findings.append(finding("XREF-005","error","Duplicate catalog_id in portfolio register","registers/catalog-portfolio.yaml","$"))
    loaded={}
    declared=manifest.get("catalogs",{})
    if not isinstance(declared,dict): raise ValueError("pins manifest must contain a catalogs mapping")
    for cid,spec in declared.items():
        row=idmap.get(cid)
        if row is None:
            findings.append(finding("XREF-005","error","Unknown catalog identity in portfolio register",str(manifest_path),"$",cid)); continue
        if not isinstance(spec,dict) or spec.get("repository")!=f"technehub-labs/{row.get('repo')}":
            findings.append(finding("XREF-005","error","Manifest repository does not match portfolio ownership mapping",str(manifest_path),"$",cid)); continue
        pin,pe=snapshot(spec.get("pinned"),manifest_path.parent,f"{cid} pinned")
        cur,ce=snapshot(spec.get("current"),manifest_path.parent,f"{cid} current")
        if pe or ce:
            findings.append(finding("XREF-005","error",pe or ce,str(manifest_path),"$",cid)); continue
        declaration = spec.get("declaration", {})
        if not isinstance(declaration, dict):
            findings.append(finding("XREF-005","error","declaration must be a mapping",str(manifest_path),"$",cid)); continue
        try:
            pi,pm=index(pin,declaration); ci,cm=index(cur,declaration)
        except (OSError,ValueError,yaml.YAMLError) as e:
            findings.append(finding("XREF-005","error",f"Cannot read catalog index: {e}",str(manifest_path),"$",cid)); continue
        loaded[cid]={"spec":spec,"pinned":pi,"current":ci,"pinned_meta":pm,"current_meta":cm}
    for source,field,block in source_refs(consumer, manifest.get('source_scan', {})):
        if isinstance(block,dict) and "__parse_error__" in block:
            findings.append(finding("XREF-005","error",f"YAML parse error: {block['__parse_error__']}",source,field)); continue
        if not isinstance(block,dict) or set(block)!=KEYS:
            missing=sorted(KEYS-set(block)) if isinstance(block,dict) else sorted(KEYS)
            extra=sorted(set(block)-KEYS) if isinstance(block,dict) else []
            findings.append(finding("XREF-005","error",f"catalog_ref must be a mapping with exactly five keys; missing={missing}, extra={extra}",source,field)); continue
        cid,eid,role=block["catalog"],block["entity_id"],block["role"]
        if not all(isinstance(block[k],str) and block[k].strip() for k in KEYS):
            findings.append(finding("XREF-005","error","All five reference values must be non-empty strings",source,field,cid,eid)); continue
        if role not in ROLES:
            findings.append(finding("XREF-005","error",f"Unrecognised role: {role}",source,field,cid,eid)); continue
        if cid not in idmap:
            findings.append(finding("XREF-005","error","Unknown catalog identity; ownership is not inferred from identifier prefixes",source,field,cid,eid)); continue
        target=loaded.get(cid)
        if not target:
            findings.append(finding("XREF-005","error","No verified pinned and current snapshots supplied",source,field,cid,eid)); continue
        spec=target["spec"]
        if block["pinned_version"]!=str(spec["pinned"].get("version","")):
            findings.append(finding("XREF-005","error","Reference pinned_version differs from verified pin manifest",source,field,cid,eid)); continue
        pinned=target["pinned"].get(eid)
        if pinned is None:
            f=finding("XREF-001","error","Target absent at immutable pinned revision",source,field,cid,eid)
            findings.append(f); refs.append({**f,"historical_resolution":"unresolved","continued_use_assessment":"not_assessed","revalidation_required":False,"rooted_identity_preserved":False}); continue
        production_values = production_lifecycle_values(spec)
        lifecycle=str(pinned.get("_xref_lifecycle",pinned.get("state",pinned.get("lifecycle_status","")))).lower()
        if block["lifecycle_status"].lower()!=lifecycle:
            findings.append(finding("XREF-003","error",f"lifecycle_status mismatch: reference={block['lifecycle_status']} pinned={lifecycle}",source,field,cid,eid))
        approval = pinned.get("_xref_approval")
        approval_configured = pinned.get("_xref_approval_configured", False)
        if approval_configured:
            pair_ok, pair_production, pair_error = approval_pair_status(lifecycle, approval)
            if not pair_ok:
                findings.append(finding("XREF-003","error",pair_error,source,field,cid,eid))
            elif not pair_production:
                findings.append(finding("XREF-003","error",f"Pinned lifecycle/approval pair '{lifecycle}/{approval}' is not production-referenceable",source,field,cid,eid))
        if lifecycle in RETIRED:
            findings.append(finding("XREF-002","error",f"Target is {lifecycle} at pinned baseline",source,field,cid,eid))
        elif lifecycle not in production_values and not approval_configured:
            findings.append(finding("XREF-003","error",f"Pinned lifecycle '{lifecycle}' is not production-referenceable",source,field,cid,eid))
        current=target["current"].get(eid); revalidate=False; assessment="admissible"
        current_state=None
        if current is None:
            revalidate=True; assessment="target_absent"
            findings.append(finding("XREF-002","warning","Target absent from current catalog; historical resolution remains intact",source,field,cid,eid))
        else:
            now=str(current.get("_xref_lifecycle",current.get("state",current.get("lifecycle_status","")))).lower()
            current_state=now
            if current.get("_xref_approval_configured", False):
                now_approval = current.get("_xref_approval")
                pair_ok, pair_production, pair_error = approval_pair_status(now, now_approval)
                if not pair_ok:
                    revalidate=True; assessment="incompatible_lifecycle_approval"
                    findings.append(finding("XREF-003","warning",f"Current lifecycle/approval pair requires re-validation: {pair_error}",source,field,cid,eid))
                elif not pair_production:
                    revalidate=True; assessment=f"non_production:{now}/{now_approval}"
                    findings.append(finding("XREF-003","warning",f"Current lifecycle/approval pair '{now}/{now_approval}' is not production-referenceable",source,field,cid,eid))
            if now in RETIRED:
                revalidate=True; assessment=now
                findings.append(finding("XREF-002","warning",f"Current target is {now}; continued use requires re-validation",source,field,cid,eid))
            elif now not in production_values and not current.get("_xref_approval_configured", False):
                revalidate=True; assessment=f"non_production:{now}"
                findings.append(finding("XREF-003","warning",f"Current lifecycle '{now}' requires continued-use re-validation",source,field,cid,eid))
        drift=(spec["pinned"].get("commit")!=spec["current"].get("commit") or str(spec["pinned"].get("version"))!=str(spec["current"].get("version")))
        if drift:
            revalidate=True
            findings.append(finding("XREF-004","warning","Current revision differs from historical pin; re-validation required, rooted identity preserved",source,field,cid,eid))
        refs.append({"source_artifact":source,"reference_field":field,"target_catalog":cid,"target_entity":eid,
            "pinned_version":block["pinned_version"],"pinned_revision":spec["pinned"]["commit"],
            "pinned_authoritative_state":lifecycle,
            "pinned_state_source":pinned.get("_xref_state_source", "lifecycle_status"),
            "pinned_approval_status":approval,
            "pinned_approval_source":pinned.get("_xref_approval_source"),
            "current_version":str(spec["current"].get("version", "")),
            "current_revision":spec["current"]["commit"],
            "current_authoritative_state":current_state,
            "current_state_source":current.get("_xref_state_source") if current is not None else None,
            "current_approval_status":current.get("_xref_approval") if current is not None else None,
            "current_approval_source":current.get("_xref_approval_source") if current is not None else None,
            "pin_drift":drift,
            "historical_resolution":"resolved","continued_use_assessment":assessment,
            "revalidation_required":revalidate,"rooted_identity_preserved":True})
    return {"schema_version":"1.0.0","validator":"CR-024","summary":{
        "references":len(refs),"findings":len(findings),
        "errors":sum(x["severity"]=="error" for x in findings),
        "warnings":sum(x["severity"]=="warning" for x in findings)},
        "findings":findings,"references":refs}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--portfolio",type=Path,default=ROOT/"registers/catalog-portfolio.yaml")
    p.add_argument("--pins",type=Path,required=True)
    p.add_argument("--consumer-root",type=Path,default=Path("."))
    p.add_argument("--report",type=Path)
    a=p.parse_args()
    mp=a.pins.resolve(); manifest=read_yaml(mp) or {}
    report=validate(read_yaml(a.portfolio.resolve()) or {},manifest,a.consumer_root.resolve(),mp)
    text=json.dumps(report,indent=2,sort_keys=True)+"\n"
    if a.report: a.report.parent.mkdir(parents=True,exist_ok=True); a.report.write_text(text,encoding="utf-8")
    else: print(text,end="")
    return 1 if report["summary"]["errors"] else 0

if __name__=="__main__": raise SystemExit(main())
