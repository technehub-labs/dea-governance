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

The adapter profiles for Information System Components, Concepts, and System Functions are based on observed public repository layouts. They are not yet owner-confirmed. Performance Metrics also requires explicit lifecycle interpretation before production use; `admitted` is not normalized to `active` or `canonical`. Empty or skeleton catalogues are not made referenceable by the existence of a portfolio row.

No production pin manifest is populated in this governance repository. Exact revisions must be selected by each consumer and confirmed against the catalogue owner's release and lifecycle policy.
