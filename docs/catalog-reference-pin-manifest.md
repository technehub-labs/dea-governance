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

The observed Concept `main` revision `dad90eb800dafc138767f58872dabaf3e73eb1ff` is recorded centrally as an unreleased reproducibility baseline, not as a production pin. Information System Components and System Functions remain unconfirmed adapter candidates. Performance Metrics still requires explicit lifecycle interpretation before production use; `admitted` is not normalized to `active` or `canonical`. Empty or skeleton catalogues are not made referenceable by the existence of a portfolio row.

No production pin manifest is populated in this governance repository. Exact historical and current revisions must be selected by each consumer and explicitly approved against the catalogue owner's release and lifecycle policy.
