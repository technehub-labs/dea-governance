# CR-024 Catalogue Adoption and Evidence Register

## Purpose

This register tracks the owner-confirmation work required before the CR-024 cross-catalogue reference validator can be used with production catalogue pins. It is an adoption-control record, not a catalogue declaration and not an admission decision for CR-024 or CR-025 / EGV-013.

The machine-readable register is `registers/catalog-reference-adoption.yaml`. It records the candidate declaration adapters identified through repository inspection, the owner decision thread, outstanding evidence, and the state of the historical/current pin pair.

## Adoption sequence

1. **Confirm declaration authority.** The catalogue owner identifies the complete authoritative declaration surface, entity identifier field, lifecycle field, and any separate admission field.
2. **Confirm semantics.** The owner defines lifecycle and admission values, their precedence, and which combinations are referenceable for each intended use context. The validator must not infer equivalence between values such as `admitted`, `active`, or `canonical`.
3. **Confirm revision pair.** The owner identifies the release/version labels and immutable Git revisions suitable for the historical pin and current comparison snapshot.
4. **Record evidence.** Record confirmer identity, confirmation date, and a durable issue/change/governance decision reference in the adoption register and consumer pin manifest.
5. **Prepare and validate snapshots.** Populate the operational pin manifest with full 40-character SHAs and unique relative snapshot paths; run manifest preflight, snapshot preparation, and the offline validator.
6. **Assess findings and adoption.** Resolve or disposition XREF findings with evidence. A successful validator run demonstrates conformance for the supplied snapshots and consumer scope; it does not itself admit CR-024 or CR-025.

## Current owner-confirmation tranche

| Catalogue | Owner decision thread | Candidate declaration shape | State |
|---|---|---|---|
| Information System Components | [Issue #16](https://github.com/technehub-labs/dea-catalog-application-components/issues/16) | Domain indexes; `components[].id`; `status` | Awaiting owner confirmation |
| Concepts | [Issue #11](https://github.com/technehub-labs/dea-catalog-concepts/issues/11) | Record-per-file; `id`; `lifecycle.status` | Awaiting owner confirmation |
| System Functions | [Issue #25](https://github.com/technehub-labs/dea-catalog-system-functions/issues/25) | Root index enumerates domain indexes; `functions[].id`; `lifecycle_status`; no separate admission field | **Owner confirmed 2026-12-23** |
| Information System Services | [Issue #9](https://github.com/technehub-labs/dea-catalog-information-system-services/issues/9) | Record-per-file; `id`; `lifecycle_status`; `governance.approval_status` | Awaiting owner confirmation |
| Integration Interfaces | [Issue #11](https://github.com/technehub-labs/dea-catalog-integration-interfaces/issues/11) | Record-per-file; `id`; `lifecycle_status`; `governance.approval_status` | Awaiting owner confirmation |

The remaining four entries are candidate shapes observed in repository trees, not ratified adapter assignments. The System Functions entry is now owner-confirmed in [Issue #25](https://github.com/technehub-labs/dea-catalog-system-functions/issues/25#issuecomment-7978213034); its declaration adapter uses the root index's enumerated domain paths rather than a broad directory glob. A lack of response from other owners remains pending, not treated as approval.

## Pin and evidence rules

- Never invent a catalogue version, commit SHA, owner, confirmation date, or evidence URL.
- A branch name or mutable tag is not an immutable pin. Use the full commit SHA and verify the prepared snapshot HEAD.
- Keep the historical pin and current comparison revision separate. Current drift can trigger revalidation; it does not rewrite historical rooted identity.
- Configure the authoritative admission field only when the owner confirms its meaning. Where no separate admission field exists, explicitly configure `admission_field: null`.
- For System Functions, the approved label is `v1-alpha/index-1.3` at `0bf44e27587a969481f7fdd2259c8f3b26d4a998`. The same revision currently supplies both historical and current views; this is not a claim of drift or of a later release.
- All 644 functions in that approved snapshot are `planned`. The current CR-024 production-referenceability gate accepts `active`/`canonical` only, so it will not permit these entries as production targets. The owner-confirmed planning/design-time eligibility is recorded, but a separate, governed non-production validation mode has not yet been implemented; do not weaken the production gate or treat pin resolution as implementation evidence.
- Do not activate a candidate adapter merely because the repository contains matching files.
- Keep runtime catalogue resolution out of scope. Snapshot preparation and validation are governance/build-time operations.

## Relationship to the pin manifest

The adoption register tracks portfolio-level owner evidence. The operational consumer manifest remains governed by [CR-024 Catalogue Reference Pin Manifest](catalog-reference-pin-manifest.md) and its preflight validator. The preflight now cross-checks every operational manifest entry against this central register: the catalogue must be enrolled and marked `owner_confirmed`; owner evidence, confirmed declaration configuration, and both immutable revisions must be populated; and the consumer manifest must match those approved values exactly. The reusable validation workflow supplies this register automatically. Do not copy candidate records into a production manifest until the owner evidence and immutable revisions are complete. The System Functions owner evidence and pin pair are now complete in the central register, but the actual consumer-owned manifest and execution evidence remain outstanding.

## Governance status

CR-024 and CR-025 / EGV-013 remain Proposed. Completion of this adoption tranche supplies implementation and adoption evidence; formal admission remains a separate governance decision.
