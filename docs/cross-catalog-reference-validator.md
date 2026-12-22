# Cross-catalog reference validator

The offline validator in registers/check_cross_catalog_refs.py implements the machine checks specified by CR-024 and proposed EGV-013 in CR-025.

## Evaluation model

Inputs are the authoritative portfolio register, a pin manifest, immutable local catalog snapshots, and a consumer repository root. The portfolio maps stable catalog_id values to owning repositories. A catalog identity is not a repository path and survives a repository rename.

Each manifest entry supplies pinned and current snapshots. Both paths must be Git checkouts whose HEAD matches the full commit SHA. The pinned snapshot establishes historical resolution; the current snapshot assesses continued use only. A later lifecycle or version change produces re-validation findings without rewriting historical resolution or rooted identity.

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

The reusable workflow expects the caller to prepare the immutable snapshots and pin manifest. It does not resolve mutable tags or fetch catalog revisions itself.
