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

## Structured temporal evidence

Each successfully resolved reference now carries machine-readable evidence for both temporal views: `pinned_authoritative_state` and its source field, `current_authoritative_state` and its source field, the current version and immutable revision, and a `pin_drift` boolean. A missing current target is represented with a null current state while historical resolution remains resolved. This allows downstream assurance and reporting to distinguish the as-of-pin assertion from the observed continued-use state without parsing finding prose. The state source identifies the configured authoritative admission field when present, otherwise the record lifecycle field.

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

The reusable workflow first runs `registers/validate_catalog_reference_pins.py`, then prepares exact snapshots from the manifest before invoking the offline validator. Operational manifests must be owner-maintained and contain verified full commit SHAs; mutable branch names and unverified tags are rejected. The preflight also requires a durable owner confirmation of the declaration surface and lifecycle/admission semantics, and checks repository ownership against the portfolio register. See [Catalogue Reference Pin Manifest](catalog-reference-pin-manifest.md) for the full contract.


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


## Multi-file declaration adapters

Some catalogue families publish their authoritative declaration across multiple domain indexes or one-record-per-file entity documents. The adapter supports three mutually exclusive selectors:

- `path`: one declaration file containing an entity list (default `CATALOG.yaml`).
- `paths_glob`: multiple declaration files, each containing an entity list at `entities_path`.
- `records_glob`: multiple files where each file is one entity record; `entities_path` is not used.
- `paths_from_index`: a root index enumerates the complete set of domain-index files; only those paths are read.

All matched files must remain within the immutable snapshot. Empty matches and duplicate entity identifiers are errors. Dotted field paths are supported for nested lifecycle values. The configured lifecycle field is read from each declaration row; `admission_field` defaults to `state` and takes precedence when present. Set it to null only when the declaration surface has no separate admission field.

### Observed OpenDEA declaration surfaces

Repository inspection and owner decisions establish the following declaration surfaces. All three adapters below are owner-confirmed; the selector follows the actual authoritative record boundary rather than a navigation or inventory index:

| Catalogue | Owner-confirmed declaration surface | Selector |
|---|---|---|
| Information System Components | Individual records at `entities/v1-alpha/components/<domain>/components/<component-directory>/component.yaml`; each record has canonical `id` and `status`. | `records_glob: entities/v1-alpha/components/*/components/*/component.yaml`, `lifecycle_field: status`, `admission_field: null` |
| System Functions | Root index `entities/v1-alpha/index.yaml` enumerates the complete domain-index set; each listed index contains `functions` rows with `id` and `lifecycle_status`. | `paths_from_index`, `index_entries_path: domains`, `index_file_field: index`, `entities_path: functions`, `lifecycle_field: lifecycle_status` |
| Concepts | One record per file under `entities/concepts/*.yaml`; canonical `id`, nested `lifecycle.status`, and no separate admission field. Admission evidence is in `provenance.change_history`. | `records_glob: entities/concepts/*.yaml`, `lifecycle_field: lifecycle.status`, `admission_field: null` |

### Information System Components adoption

The owner-confirmed adapter is:

~~~yaml
declaration:
  records_glob: entities/v1-alpha/components/*/components/*/component.yaml
  id_field: id
  lifecycle_field: status
  admission_field: null
~~~

The schema-controlled lifecycle values are `proposed`, `active`, `deprecated` and `retired`. Only `active` records may be newly referenced, and only when the record is unique and present, schema-valid, assigned to a registered domain, structurally/semantically/governance-conformant, and the catalogue-wide reference-integrity result has zero unresolved endpoints. `Deprecated` records may be retained only by existing consumers under a migration plan; `proposed` and `retired` are not eligible new targets.

A record-level `cross_catalogue: partial` indicates incomplete outgoing relationship coverage. It does not independently disqualify a record as a target when the target's mandatory gates pass, and it never resolves or authorises a declared forward endpoint. The authoritative records are the individual `component.yaml` files; domain and catalogue indexes are projections.

The owner selected post-CR-IS-CAT-02G merge SHA `8a688a168b3e5c7ba244801d186eb0dfc408aaa4` as the immutable consumer pin. The `v1-alpha` directory designation and internal index history `1.5` are not published release versions. The central register records the owner-approved traceability label `snapshot-2026-12-23` for both the historical pin and current comparison, each resolving to `8a688a168b3e5c7ba244801d186eb0dfc408aaa4`. This is a governance label, not a published release, semantic version or Git tag. It is valid as the current comparison only as of the approval observation date; later changes require a newly approved label/SHA pair.

The concepts repository's `reconciliation/target-index.yaml` is a pinned *outbound target snapshot*, not its entity declaration surface; it must not be used as the Concepts entity index.

Other register rows marked `index: bespoke` require qualification rather than automatic treatment:

- **Roles** and **Skills** now expose root `CATALOG.yaml` files with `catalog.entities`, `id` and `lifecycle_status`. The historical bespoke designation does not require a custom adapter for the observed current shape.
- **Performance Metrics** exposes `CATALOG.yaml` with `catalog.entities` as its generated registry projection; each entry's `path` resolves to the authoritative sharded entity record. The owner has confirmed `id` as canonical identity and `lifecycle_status` as the authoritative lifecycle/admission field. Under CR-MET-025, `admitted` is eligible for consideration in new references, while `candidate` is excluded. The validator enables `admitted` as a production-referenceable lifecycle value only in the owner-confirmed Performance Metrics pin specification, and only for records that also pass each consumer's applicable schema, dual-anchor, evidence, formula, MECE and other conformance gates. Other catalogues do not inherit this lifecycle mapping. There is no separate admission or approval field.
- **Tenets** exposes a standard `CATALOG.yaml` but currently declares an empty entity list.
- **Blueprints** has no populated entity declaration surface in the inspected tree; its register state is skeleton. It is not yet a resolvable target catalogue.
- **Application Components** has individual authoritative `component.yaml` records; its domain and catalogue indexes are projections. **System Functions** uses a root-index-enumerated set of domain indexes whose `functions` collections are authoritative.

The Application Components, System Functions, Concepts, Information System Components, Business Capabilities, Business Objects and Performance Metrics declaration surfaces and lifecycle/admission semantics are owner-confirmed in `registers/catalog-reference-adoption.yaml`. Owner confirmation establishes the adapter contract; it does not automatically establish a production pin or make every lifecycle state eligible for production references. Application Components has an owner-selected immutable post-merge SHA but still needs an approved version label and current comparison pair. System Functions has an owner-approved `v1-alpha/index-1.3` baseline; its `planned` records are planning/design-time references only. Concepts retains an unreleased source observation rather than a production pin. Every consumer must still satisfy the applicable historical/current pin requirements in its operational manifest.


## Independent lifecycle and approval controls

A catalogue adapter may declare both `lifecycle_field` and `approval_field`. These fields are independent controls and are evaluated conjunctively; approval does not promote or overwrite lifecycle. The optional `admission_field` remains reserved for an authoritative catalogue admission/index state where the owner confirms that it takes precedence over the record lifecycle.

For Integration Interfaces, the owner-confirmed record adapter is:

```yaml
declaration:
  records_glob: entities/v1-alpha/interfaces/*/*/interface.yaml
  id_field: id
  lifecycle_field: lifecycle_status
  admission_field: null
  approval_field: governance.approval_status
```

The confirmed lifecycle/approval combinations are:

| Lifecycle | Approval status | Conformance | New production references |
|---|---|---|---|
| proposed | proposed or under_review | valid | no |
| planned | approved | valid | no |
| active | approved | valid | yes |
| deprecated | approved | valid | no; existing references require migration/continuity handling |
| retired | approved | valid | no; historical resolution only |

The two fields are validated independently against their respective schema-controlled enumerations; no cross-field pairing is imposed by the catalogue schema. Only the `active` plus `approved` conjunction is eligible for a new production reference. Other schema-valid combinations remain valid record states but are not referenceable for new production use. Missing or unknown values fail conformance. The validator records lifecycle and approval separately in temporal evidence, checks the pinned pair for historical eligibility, and assesses the current pair for continued-use revalidation.

The Integration Interfaces owner confirmation is recorded in `registers/catalog-reference-adoption.yaml`. The observed current source commit is recorded there as evidence, not as a production pin. The catalogue has no published release tag; `v1-alpha` identifies the record layout, not a release. Production preflight remains blocked until the owner approves both the historical pinned version/revision and current version/revision pair.


## Information System Services adoption

The owner-confirmed ISS declaration uses one authoritative record per file:

~~~yaml
declaration:
  records_glob: entities/v1-alpha/services/*/*/service.yaml
  id_field: id
  lifecycle_field: lifecycle_status
  admission_field: null
  approval_field: governance.approval_status
~~~

The ISS lifecycle and governance approval fields are independent. New production references require both `lifecycle_status: active` and `governance.approval_status: approved`, in addition to the catalogue's own admission and conformance gates. The adapter must not map approval into `admission_field`, because doing so would overwrite lifecycle and erase the conjunctive rule.

The owner-confirmed historical source snapshot is `d06806e6fe2d1083bb90f9727368528476668bc2`. The catalogue owner has approved the immutable adoption snapshot pair recorded in `registers/catalog-reference-pins.yaml`: historical `snapshot-2026-12-15` and current `snapshot-2026-12-23`. These labels are governance identifiers, not published release tags. Comparison shows only the CR-024 declaration and its index were added after the historical snapshot, with no service-record changes. Both exact commits are fetched and HEAD-verified by the acceptance workflow.


## Root-index-enumerated declaration adapters

Where a catalogue root index defines the complete set of domain indexes, use `paths_from_index` rather than a broad filesystem glob. The adapter resolves only the paths listed by that root index. Unlisted directories cannot silently become part of the authoritative entity population.

For the Information System Function Catalogue:

~~~yaml
declaration:
  paths_from_index: entities/v1-alpha/index.yaml
  index_entries_path: domains
  index_file_field: index
  entities_path: functions
  id_field: id
  lifecycle_field: lifecycle_status
  admission_field: null
~~~

Each listed path is resolved relative to the root index and must remain within the immutable snapshot. Empty lists, missing files, duplicate paths and path traversal are rejected. The selected `functions` collections are then indexed by `id`. This follows the owner's declared authority boundary rather than inferring completeness from directory layout.


## Operational ISS pin pair and acceptance run

The ISS operational pin manifest is `registers/catalog-reference-pins.yaml`. It carries two immutable adoption snapshot identifiers:

| View | Snapshot label | Immutable commit |
|---|---|---|
| Historical pin | `snapshot-2026-12-15` | `d06806e6fe2d1083bb90f9727368528476668bc2` |
| Current assessment | `snapshot-2026-12-23` | `7e54586dfb7ff4148d65b561c6707cef9b6660ea` |

These are governance labels for exact Git snapshots, not release tags or catalogue version claims. The record adapter is owner-confirmed and reads one service record per file, using `id`, `lifecycle_status`, and `governance.approval_status` independently.

The `iss-snapshot-acceptance` CI job runs the operational preflight, fetches both exact ISS commits, verifies each checkout HEAD, and runs the offline consumer validator against the System Functions consumer baseline at `0bf44e27587a969481f7fdd2259c8f3b26d4a998`. The job uploads the machine-readable report as `iss-consumer-xref-acceptance`. A zero-reference report is recorded as a clean scan with no consumer references exercised; it is not evidence that a production service reference has been accepted. Any future consumer reference must satisfy the historical active/approved conjunction and current continued-use assessment.


### Recorded ISS acceptance evidence

The operational run completed successfully on 2026-12-23:

- Run: [CI run 51243206799](https://github.com/technehub-labs/dea-governance/actions/runs/51243206799).
- All six CI jobs passed, including the ISS snapshot acceptance job.
- Preflight: valid.
- Snapshot preparation: both exact ISS commits were fetched and their checkout HEADs verified.
- Consumer validator: 0 references, 0 findings, 0 errors and 0 warnings against System Functions commit `0bf44e27587a969481f7fdd2259c8f3b26d4a998`.
- Machine-readable report: [`iss-consumer-xref-acceptance` artifact](https://github.com/technehub-labs/dea-governance/actions/runs/51243206799/artifacts/17623594443).

The zero-reference result is a successful scan, not a production-reference acceptance. Full run metadata, snapshot SHAs, consumer baseline, artifact digest and interpretation are retained in `registers/acceptance-evidence/CR-024-ISS-2026-12-23.yaml`.
