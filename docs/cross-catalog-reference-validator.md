# Cross-catalog reference validator

The offline validator in registers/check_cross_catalog_refs.py implements the machine checks specified by CR-024 and proposed EGV-013 in CR-025.

## Evaluation model

Inputs are the authoritative portfolio register, a pin manifest, immutable local catalog snapshots, and a consumer repository root. The portfolio maps stable catalog_id values to owning repositories. A catalog identity is not a repository path and survives a repository rename. The initial namespace uses explicit urn:opendea:catalog:* identities recorded in the portfolio register; consumers must use the registered value, not construct one from an identifier prefix.

Each manifest entry supplies pinned and current snapshots. The CI preparation helper fetches only the full commit SHAs declared in the manifest. The validator itself makes no network requests and verifies that each local Git checkout HEAD matches the declared SHA. The pinned snapshot establishes historical resolution; the current snapshot assesses continued use only. A later lifecycle or version change produces re-validation findings without rewriting historical resolution or rooted identity.

## Required reference block

```yaml
catalog_ref:
  catalog: urn:opendea:catalog:skills
  pinned_version: "1.0.0"
  entity_id: skills:skill-example
  lifecycle_status: active
  role: skill
```

Exactly five keys are required. Roles are governed by CR-025. Unknown ownership is never inferred from identifier prefixes. No catalog back-reference is created and deployed runtimes do not use this validator.

## Findings

- XREF-001: target absent at pinned revision.
- XREF-002: retired/deprecated target; historical and current findings are distinguished.
- XREF-003: lifecycle not admissible for production use.
- XREF-004: current revision differs from historical pin; re-validation required.
- XREF-005: malformed reference, unknown catalog, invalid snapshot or unresolved scope.

## Local execution

```bash
python -m pip install pyyaml pytest
python -m pytest -q registers/test_check_cross_catalog_refs.py
python registers/check_cross_catalog_refs.py --pins path/to/pins.yaml --consumer-root path/to/consumer --report xref-report.json
```

The reusable workflow prepares exact snapshots from the manifest before invoking the offline validator. The manifest must be owner-maintained and contain verified full commit SHAs; mutable branch names and unverified tags are rejected.


## Catalogue declaration adapters

The pin manifest may provide a `declaration` mapping per catalogue. This allows a governed catalogue whose authoritative entity declaration is not stored in the standard root `CATALOG.yaml` layout to be validated without guessing its structure.

Supported selectors are:

- `path`: declaration file relative to the snapshot root (default: `CATALOG.yaml`).
- `entities_path`: dot-separated mapping path to the entity list (default: `catalog.entities`).
- `id_field`: entity identifier field (default: `id`).
- `lifecycle_field`: record lifecycle field (default: `lifecycle_status`).
- `admission_field`: authoritative admission field, taking precedence when present (default: `state`).

The declaration file must exist inside the immutable snapshot. The selected entity collection must be a list. A declaration adapter is configuration for reading an existing authoritative surface; it does not make a non-authoritative file authoritative. The catalogue owner must identify and maintain the correct surface and field mapping.

Example:

~~~yaml
declaration:
  path: indexes/catalog-index.yaml
  entities_path: registry.records
  id_field: key
  lifecycle_field: lifecycle
  admission_field: admission
~~~

## Source scan boundaries

The consumer scan defaults to YAML and YML files and retains built-in exclusions for repository metadata and generated/research/build areas. A pin manifest can add explicit, repository-relative exclusions:

~~~yaml
source_scan:
  extensions: [".yaml", ".yml"]
  exclude_paths:
    - docs/archived-reference-fixtures.yaml
  exclude_globs:
    - examples/fixtures/*.yaml
    - generated/reports/*.yml
~~~

Exclusions are deliberately narrow and path-based. Absolute paths and parent-directory traversal are rejected. They do not suppress references by identifier prefix, field name, or broad semantic category. The catalogue declaration files are not scanned as consumer artifacts. Exclusion decisions should be reviewed and retained as evidence in the consumer's pin manifest.
