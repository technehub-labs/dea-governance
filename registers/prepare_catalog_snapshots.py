#!/usr/bin/env python3
"""Prepare exact Git catalog snapshots for the CR-024 offline validator.

This CI helper fetches only full commit SHAs from the repository recorded in the
portfolio-backed manifest. The validator itself remains offline and re-verifies
each checkout HEAD before reading its CATALOG.yaml.
"""
from __future__ import annotations
import argparse, re, subprocess
from pathlib import Path
import yaml

SHA = re.compile(r"^[0-9a-f]{40}$")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pins",type=Path,required=True)
    a=p.parse_args()
    manifest_path=a.pins.resolve()
    data=yaml.safe_load(manifest_path.read_text(encoding="utf-8")) or {}
    catalogs=data.get("catalogs",{})
    if not isinstance(catalogs,dict):
        raise SystemExit("pins manifest catalogs must be a mapping")
    for cid,spec in catalogs.items():
        if not isinstance(spec,dict) or not isinstance(spec.get("repository"),str):
            raise SystemExit(f"{cid}: repository is required")
        repository=spec["repository"]
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",repository):
            raise SystemExit(f"{cid}: invalid GitHub repository name")
        for view in ("pinned","current"):
            item=spec.get(view)
            if not isinstance(item,dict):
                raise SystemExit(f"{cid}: {view} snapshot declaration missing")
            commit=str(item.get("commit","")).lower()
            if not SHA.fullmatch(commit):
                raise SystemExit(f"{cid}: {view} commit must be a full 40-character SHA")
            raw=item.get("path")
            if not isinstance(raw,str) or not raw:
                raise SystemExit(f"{cid}: {view} path is required")
            destination=(manifest_path.parent/raw).resolve()
            try: destination.relative_to(manifest_path.parent)
            except ValueError: raise SystemExit(f"{cid}: {view} path escapes manifest directory")
            if destination.exists() and any(destination.iterdir()):
                raise SystemExit(f"{cid}: refusing to overwrite non-empty snapshot path {destination}")
            destination.mkdir(parents=True,exist_ok=True)
            subprocess.run(["git","init","-q",str(destination)],check=True)
            subprocess.run(["git","-C",str(destination),"fetch","--quiet","--depth=1",
                            f"https://github.com/{repository}.git",commit],check=True)
            subprocess.run(["git","-C",str(destination),"checkout","--quiet","--detach","FETCH_HEAD"],check=True)
            actual=subprocess.check_output(["git","-C",str(destination),"rev-parse","HEAD"],text=True).strip()
            if actual!=commit: raise SystemExit(f"{cid}: {view} checkout SHA mismatch: {actual}")
            print(f"Prepared {cid} {view} at {actual}")
    return 0

if __name__=="__main__": raise SystemExit(main())
