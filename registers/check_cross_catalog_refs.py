#!/usr/bin/env python3
"""Offline CR-024 validator. Historical and current catalog snapshots are distinct.

Every snapshot path must be a Git checkout whose HEAD equals its declared
40-character commit SHA. No network access or runtime catalog resolution occurs.
"""
from __future__ import annotations
import argparse, json, re, subprocess
from pathlib import Path
from typing import Any
import yaml

ROOT = Path(__file__).resolve().parent.parent
KEYS = {"catalog", "pinned_version", "entity_id", "lifecycle_status", "role"}
ROLES = {"skill","capability","process","data","information","interface","component","guardrail","model","assessment"}
PRODUCTION = {"active","canonical"}
RETIRED = {"retired","deprecated","prohibited","withdrawn"}
COMMIT = re.compile(r"^[0-9a-f]{40}$")
EXCLUDED = {".git",".github","__pycache__","research","generated","build","dist"}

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
    if not (path/"CATALOG.yaml").is_file(): return None, f"{label}: root CATALOG.yaml missing"
    return path, None

def index(path: Path):
    doc = read_yaml(path/"CATALOG.yaml") or {}
    meta = doc.get("catalog",{}) or {}
    rows = meta.get("entities",[])
    if not isinstance(rows,list): raise ValueError("CATALOG.yaml catalog.entities must be a list")
    return {r["id"]:r for r in rows if isinstance(r,dict) and isinstance(r.get("id"),str)}, meta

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

def source_refs(root: Path):
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in {".yaml",".yml"}: continue
        rel=path.relative_to(root)
        if path.name=="CATALOG.yaml" or any(p in EXCLUDED for p in rel.parts): continue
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
        try:
            pi,pm=index(pin); ci,cm=index(cur)
        except (OSError,ValueError,yaml.YAMLError) as e:
            findings.append(finding("XREF-005","error",f"Cannot read catalog index: {e}",str(manifest_path),"$",cid)); continue
        loaded[cid]={"spec":spec,"pinned":pi,"current":ci,"pinned_meta":pm,"current_meta":cm}
    for source,field,block in source_refs(consumer):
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
        lifecycle=str(pinned.get("state",pinned.get("lifecycle_status",""))).lower()
        if block["lifecycle_status"].lower()!=lifecycle:
            findings.append(finding("XREF-003","error",f"lifecycle_status mismatch: reference={block['lifecycle_status']} pinned={lifecycle}",source,field,cid,eid))
        if lifecycle in RETIRED:
            findings.append(finding("XREF-002","error",f"Target is {lifecycle} at pinned baseline",source,field,cid,eid))
        elif lifecycle not in PRODUCTION:
            findings.append(finding("XREF-003","error",f"Pinned lifecycle '{lifecycle}' is not production-referenceable",source,field,cid,eid))
        current=target["current"].get(eid); revalidate=False; assessment="admissible"
        if current is None:
            revalidate=True; assessment="target_absent"
            findings.append(finding("XREF-002","warning","Target absent from current catalog; historical resolution remains intact",source,field,cid,eid))
        else:
            now=str(current.get("state",current.get("lifecycle_status",""))).lower()
            if now in RETIRED:
                revalidate=True; assessment=now
                findings.append(finding("XREF-002","warning",f"Current target is {now}; continued use requires re-validation",source,field,cid,eid))
            elif now not in PRODUCTION:
                revalidate=True; assessment=f"non_production:{now}"
                findings.append(finding("XREF-003","warning",f"Current lifecycle '{now}' requires continued-use re-validation",source,field,cid,eid))
        drift=(spec["pinned"].get("commit")!=spec["current"].get("commit") or str(spec["pinned"].get("version"))!=str(spec["current"].get("version")))
        if drift:
            revalidate=True
            findings.append(finding("XREF-004","warning","Current revision differs from historical pin; re-validation required, rooted identity preserved",source,field,cid,eid))
        refs.append({"source_artifact":source,"reference_field":field,"target_catalog":cid,"target_entity":eid,
            "pinned_version":block["pinned_version"],"pinned_revision":spec["pinned"]["commit"],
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
