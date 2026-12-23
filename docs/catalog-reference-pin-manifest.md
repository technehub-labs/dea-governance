# CR-024 Catalogue Reference Pin Manifest

## Purpose

A pin manifest is the consumer-side, reproducible declaration of the exact catalogue revisions used to resolve embedded `catalog_ref` blocks. It binds a canonical portfolio identity to its owning repository, an immutable historical pin, a current comparison snapshot, and an explicitly configured declaration adapter.

The manifest is operational input to the CR-024 validator. It is not itself an admission decision for CR-024 or CR-025 / EGV-013.

## Required structure

- `schema_version: "1.0.0"`.
- `catalogs`, keyed by the canonical `catalog_id` from `registers/catalog-portfolio.yaml`.
- `repository`, exactly matching the repository allocated to that identity in the portfolio register.
- `owner_confirmation`, with `status: confirmed`, `confirmed_by`, ISO `confirmed_at`, and an `evidence` reference.
- `pinned` and `current` views, each with a non-empty catalogue version label, a full 40-character Git commit SHA, and a unique relative snapshot path.
- Optional `declaration` adapter fields where the authoritative declaration does not use the default `CATALOG.yaml` layout.

The preflight checks repository ownership against the portfolio register. It rejects unconfirmed declaration surfaces, mutable branch/tag references in place of full commit SHAs, unsafe or duplicate snapshot paths, and unknown catalogue identities.

## Owner confirmation boundary

The owner confirmation is specifically about two things:

1. **Declaration authority** — the exact file or file pattern that the catalogue owner designates as the authoritative entity declaration surface, including the ID and lifecycle fields.
2. **Lifecycle and admission semantics** — the meaning of the configured lifecycle field and any separate admission field, including which values are referenceable in the intended use context.

A repository inspection can establish what files currently contain. It cannot establish that those files are the owner-designated authoritative surface or settle the semantics of values such as `admitted`, `candidate`, or `canonical`. Candidate adapters documented in the validator guide therefore remain candidates until their owners confirm them.

The evidence reference should point to a durable owner decision, such as a catalogue issue, change record, or repository governance document. Do not populate `confirmed_by`, `confirmed_at`, or `evidence` speculatively.

## Reproducibility and temporal semantics

- `pinned` is the immutable historical basis against which the consumer's rooted reference is resolved.
- `current` is a separately captured immutable revision used to assess continued use and revalidation.
- Both commits must be full Git SHAs. Version labels are retained for catalogue-level traceability; they do not replace the immutable commit.
- Snapshot directories are prepared from those exact commits and the validator independently checks each checkout's HEAD.
- A current revision difference may trigger XREF-004 revalidation. It does not rewrite or retroactively invalidate the consumer's historical rooted identity.
- Runtime catalogue resolution is not introduced. Snapshot preparation and validation are build/governance-time operations.

## Execution

Run the preflight before snapshot preparation:

```bash
python registers/validate_catalog_reference_pins.py --pins path/to/catalog-reference-pins.yaml
python registers/prepare_catalog_snapshots.py --pins path/to/catalog-reference-pins.yaml
python registers/check_cross_catalog_refs.py --pins path/to/catalog-reference-pins.yaml --consumer-root .
```

The reusable workflow also runs this preflight, so an unconfirmed candidate manifest cannot silently become an operational validation input.

## Current adoption state

The Concept adapter is owner-confirmed under [dea-catalog-concepts CR-CON-08](https://github.com/technehub-labs/dea-catalog-concepts/pull/12) and [issue #11](https://github.com/technehub-labs/dea-catalog-concepts/issues/11). Its confirmed selector is `records_glob: entities/concepts/*.yaml`, with `id_field: id`, `lifecycle_field: lifecycle.status`, and `admission_field: null`. Admission is evidenced through owner-governed change requests in each record's `provenance.change_history`; only `active` records are eligible for new references, subject to scope and relationship constraints.

The Concepts adapter is owner-confirmed, but its observed `main` revision `dad90eb800dafc138767f58872dabaf3e73eb1ff` remains an unreleased reproducibility baseline rather than a production pin.

The Information System Components adapter is owner-confirmed under [CR-IS-CAT-02G / PR #17](https://github.com/technehub-labs/dea-catalog-application-components/pull/17) and [issue #16](https://github.com/technehub-labs/dea-catalog-application-components/issues/16). Its authoritative selector is `records_glob: entities/v1-alpha/components/*/components/*/component.yaml`, with `id_field: id`, `lifecycle_field: status`, and no separate admission field. The owner selected post-merge SHA `8a688a168b3e5c7ba244801d186eb0dfc408aaa4` as the immutable consumer pin. The `v1-alpha` directory designation and internal index history `1.5` are not published release versions; the operational version label and current comparison pair remain to be completed.

The System Functions adapter is owner-confirmed with the root-index-enumerated selector and the owner-approved `v1-alpha/index-1.3` baseline at `0bf44e27587a969481f7fdd2259c8f3b26d4a998`. All 644 entries are `planned`: they are resolvable for planning/design-time use, not evidence of implementation or operational availability. The central adoption register records this baseline without silently promoting planned records to production-referenceable status.

Performance Metrics is owner-confirmed through [issue #21](https://github.com/technehub-labs/dea-catalog-metrics/issues/21#issuecomment-7978925095). Its generated `CATALOG.yaml` registry projection selects `catalog.entities`; entity records remain authoritative. `id` is canonical, `lifecycle_status` is the sole lifecycle/admission field, `admitted` is eligible for consideration in new references subject to consumer conformance gates, and `candidate` is excluded. The initial historical/current pair uses governance-only label `snapshot-2026-12-23` at immutable CR-MET-025 SHA `998808e4f2e614a28c907c88c383abc40e226476`; this is not a published release. Empty or skeleton catalogues are not made referenceable by the existence of a portfolio row.

The central adoption register records owner confirmations and approved source baselines. A consumer's operational pin manifest must still identify its exact historical and current snapshots and obtain the required owner approvals; no runtime catalogue resolution is introduced.


### Information System Components — owner-approved snapshot pair

The owner has approved `snapshot-2026-12-23` as a governance traceability label for immutable commit `8a688a168b3e5c7ba244801d186eb0dfc408aaa4`. This is **not** a published release, semantic version or Git tag. The same label/SHA is recorded for the historical pin and current comparison because this is the latest `main` commit observed on 2026-12-23; no later catalogue revision was present in the commit history at approval time.

Consumers may now copy this exact pair into their own operational manifests, subject to the confirmed active-only lifecycle and independent admission/conformance gates. A subsequent current revision must receive a new owner-approved traceability label and full SHA; the current target must not float with `main`.


### Concepts — owner-approved bootstrap snapshot pair

The catalogue owner approved the same immutable revision for both historical and current views, recorded in [issue #11](https://github.com/technehub-labs/dea-catalog-concepts/issues/11#issuecomment-7982637702). Both use the governance traceability label `unreleased` and commit `dad90eb800dafc138767f58872dabaf3e73eb1ff`. This is not a published release or production-use approval. The catalogue remains `proposed`; only `active` records may be considered for new references, subject to all applicable conformance, scope, relationship and consumer admission gates. A later current comparison revision requires separate explicit approval; the historical baseline does not move implicitly.


### Business Capabilities — owner-approved bootstrap snapshot pair

The owner confirmed the declaration surface in [Business Capabilities issue #130](https://github.com/technehub-labs/dea-catalog-business-capabilities/issues/130#issuecomment-7984780771): `entities/v1-alpha/*/capabilities-capability-*.yaml`, canonical `id`, and lifecycle `lifecycle_status`. Candidate records are excluded; the approved snapshot contains 40 canonical records. The same immutable revision `079b5a1a2b5cb9b02b9c6e203e1d500cf2243478` is approved for pinned and current views under traceability label `git-079b5a1a2b5cb9b02b9c6e203e1d500cf2243478`. Only `active` records are eligible for new production references. The label is not a published release.

### Business Objects — owner-approved bootstrap snapshot pair

The owner confirmed the declaration surface in [Business Objects issue #35](https://github.com/technehub-labs/dea-catalog-business-objects/issues/35#issuecomment-7984781500): `entities/v1-alpha/*/objects-object-*.yaml`, canonical `id`, and lifecycle `lifecycle_status`. `current_state` and `state_history` are not lifecycle authority. The approved snapshot contains 74 canonical records, all observed as `active`. The same immutable revision `66460446c7e250af303756ada53ccae35372c9ee` is approved for pinned and current views under traceability label `git-66460446c7e250af303756ada53ccae35372c9ee`. Only `active` records are eligible for new production references; other or unknown lifecycle values fail closed pending explicit mapping. The label is not a published release.

These approvals qualify the catalogues as targets; they do not create reverse references to Concepts. The Concepts catalogue remains `proposed`, and its owner-approved `unreleased` baseline remains separate from production-use authorization.


### Performance Metrics — owner-confirmed CR-MET-025 baseline pair

The owner confirmed [the declaration boundary and lifecycle semantics](https://github.com/technehub-labs/dea-catalog-metrics/issues/21#issuecomment-7978925095). `CATALOG.yaml` → `catalog.entities` is the generated registry projection; each `path` resolves to an authoritative sharded entity record. `id` is canonical and `lifecycle_status` is the sole lifecycle/admission field. The 4,407 `admitted` records may be considered for new references subject to consumer-specific schema, dual-anchor, evidence, formula, MECE and other conformance gates; 26 `candidate` records are excluded.

The initial historical and current views both use governance-only label `snapshot-2026-12-23` and immutable commit `998808e4f2e614a28c907c88c383abc40e226476` (CR-MET-025). This is not a published release, semantic version or Git tag. The historical baseline remains fixed; only a later owner-approved immutable revision may advance current.
