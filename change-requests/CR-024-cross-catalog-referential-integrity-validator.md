# CR-024: Cross-Catalog Referential-Integrity Validator

| Field | Value |
|---|---|
| CR id | CR-024 |
| Owner | Emmanuel A. Otchere |
| Author | TechNeHub Labs — prepared with AI assistance under owner direction; owner review required before merge |
| Reviewer | Emmanuel A. Otchere (pending) |
| Status | Proposed |
| Date | 2026-12-22 |
| Scope | `registers/check_cross_catalog_refs.py`, `registers/test_check_cross_catalog_refs.py`, `.github/workflows/cross-catalog-refs.yml`, `docs/reports/XREF-PILOT-2026-12-21.md`, change-request register and changelog |
| Related | CR-025 / proposed EGV-013; CR-012; CR-013 / CR-014 portfolio register and reconciler conventions; CR-021 R6 pin-truth; AO-ATP-004 / Agentic-Operation agent-conformance PR #6 |

## 1. Objective

Establish an organisation-wide, offline, reusable cross-catalog referential-integrity validator and CI workflow. The validator SHALL check references embedded in consuming artifacts against their declared catalog pins, verify target ownership and lifecycle at that pinned baseline, and separately assess whether subsequent upstream changes require re-validation of continued use.

The validator is the enforcement companion to CR-025 / EGV-013. It does not replace catalog-specific semantic validation and does not transfer ownership of entity definitions from their authoritative catalogs.

## 2. Normative referenceability semantics

The validator SHALL implement the following five referenceability semantics:

1. **Authoritative catalog admission state.** Where the owning catalog declares an authoritative admission/index state, that state governs referenceability according to the catalog's approved semantics. Record-level lifecycle fields SHALL NOT silently override an authoritative admission state. Where no authoritative catalog state exists, the owning record's lifecycle state governs.
2. **Catalog-specific declaration surfaces.** Catalogs without a standard `CATALOG.yaml` index may expose authoritative entity declarations through their governed domain/index files. Such declarations are target declarations, not automatically reference-source artifacts.
3. **Source-surface boundaries.** Research material, generated indexes and declaration files SHALL be excluded from reference-source scanning unless an explicit, governed mode includes them. Exemptions SHALL be narrow, documented and tested.
4. **Record-local relationship identity.** Record-local relationship identifiers that are explicitly defined as non-cross-catalog identities may be exempted from target resolution. The exemption SHALL NOT become a general prefix-based bypass for entity references.
5. **Temporal semantics — historical resolution and continued use.** In accordance with CR-025 / EGV-013:
   - references are evaluated historically against the exact immutable catalog revision identified by the embedded pin;
   - a later upstream change SHALL NOT retroactively invalidate or rewrite the rooted identity of the referencing artifact;
   - later upstream lifecycle or version changes SHALL be reported separately as continued-use re-validation signals, including XREF-002, XREF-003 and XREF-004 as applicable;
   - references remain one-way and embedded; catalogs SHALL NOT maintain authoritative back-references to consuming artifacts; and
   - validation is an authoring/conformance activity. A deployed runtime SHALL NOT resolve catalog references or depend on live catalog availability.

## 3. Validation rules

| Rule | Required behaviour |
|---|---|
| XREF-001 | Detect a dangling target: the entity does not exist in the declared owning catalog at the pinned revision. |
| XREF-002 | Detect a target retired, deprecated or otherwise prohibited at the relevant evaluation baseline. Historical and current findings SHALL be distinguished. |
| XREF-003 | Detect a target whose lifecycle/admission state is not permitted for the declared usage context. Historical and current findings SHALL be distinguished. |
| XREF-004 | Detect upstream pin drift and trigger continued-use re-validation. A newer upstream revision SHALL NOT be reported as retroactive invalidation of the historical reference. |
| XREF-005 | Detect a target outside the declared/available catalog scope. Unknown ownership SHALL remain unresolved; it SHALL NOT be guessed from an ungoverned prefix map. |

Severity and enforcement mode SHALL be explicit. A production-bound gate SHALL fail for unresolved, dangling or prohibited references. Permissive modes SHALL be bounded to declared migration or non-production contexts and SHALL NOT silently convert findings into conformant production references.

## 4. Required implementation

### 4.1 Historical and current evaluation inputs

The validator SHALL accept two logically distinct catalog views:

- **Pinned catalog inputs:** immutable catalog revisions used to resolve the historical reference assertion.
- **Current catalog inputs:** current governed revisions used only to assess subsequent changes and continued-use admissibility.

A single mutable working tree SHALL NOT be used to claim both historical resolution and current-state assessment. The pin-to-commit mapping SHALL be reproducible and retained as evidence.

### 4.2 Five-key block validation

The validator SHALL validate the exact EGV-013 `catalog_ref` block:

- exactly `catalog`, `pinned_version`, `entity_id`, `lifecycle_status`, and `role`;
- canonical catalog identity resolved through the portfolio register;
- catalog ownership of the target identifier;
- immutable resolution of the declared version;
- target existence and lifecycle agreement at the pinned revision; and
- membership of `role` in the governed vocabulary.

Unstructured scalar identifier scanning MAY remain as a legacy discovery/migration aid, but SHALL NOT be treated as proof that a reference conforms to EGV-013.

### 4.3 Separate result dimensions

The machine-readable report SHALL distinguish at least:

- `historical_resolution`;
- `continued_use_assessment`;
- `revalidation_required`;
- `rooted_identity_preserved`; and
- the source artifact, reference field, target catalog, target entity, pinned version and immutable revision.

XREF-002/003/004 findings against later upstream state SHALL identify the current-state observation and SHALL NOT overwrite the historical resolution result.

### 4.4 One-way references and runtime boundary

The validator and reusable workflow SHALL NOT create an authoritative reverse-reference register in owning catalogs. A derived consumer inventory may be generated by scanning referencing artifacts, but it is evidence only and is not an upstream catalog dependency.

The reusable CI workflow performs authoring/conformance validation. Runtime independence SHALL be demonstrated by a separate Agentic-Operation assurance test: an already deployed agent must execute under its established deployment contract without making a catalog-resolution request, including when the upstream catalog is unavailable. This runtime test is not claimed as a capability of the offline Python validator.

## 5. Pilot evidence

The Agentic-Operation / agent-conformance pilot handover reports seven catalogues, 12,231 indexed entities and 16,724 references checked. It reports 83 error findings: 82 dangling references originating in the ISF catalog and one reference to a retired Business Process target. It also reports 1,405 non-active warnings and 1,929 out-of-scope informational findings.

These figures are the reported pilot baseline, not a claim that the governance-repository implementation has independently reproduced the run. The implementation PR SHALL include the raw machine-readable report, exact source catalog revisions, validator revision, command/configuration and execution date. Findings SHALL retain source-file and field provenance.

## 6. Acceptance criteria

- [ ] Validator and tests are landed in the governance repository under `registers/`.
- [ ] Historical resolution uses exact pinned immutable catalog revisions.
- [ ] Continued-use assessment uses separately supplied current catalog revisions.
- [ ] The exact five-key EGV-013 block is machine-validated.
- [ ] Catalog identity and entity ownership are checked against the authoritative portfolio register and owning catalog.
- [ ] Lifecycle is validated as-of-pin and is not consumer-overridable.
- [ ] XREF-002/003/004 distinguish historical validity from subsequent re-validation.
- [ ] Forward-reference and migration dispositions are explicit, owned and bounded.
- [ ] Unit tests cover historical/current divergence, immutable pin mapping, lifecycle transitions, one-way references and malformed reference blocks.
- [ ] Reusable CI workflow is available for catalog adoption and fails on prohibited production references.
- [ ] Pilot report is reproducible and contains exact source revisions and provenance.
- [ ] Runtime independence is separately demonstrated in the Agentic-Operation runtime assurance suite.
- [ ] Existing ISF CR-01R reference-resolution safeguards are preserved or demonstrably improved.

## 7. Dependencies and governance

CR-024 implements the reference contract proposed by CR-025 / EGV-013. CR-025 is the normative source for the five-key block and temporal semantics; CR-024 SHALL NOT introduce a competing interpretation.

CR-012 is currently recorded as Proposed in the governance register. This CR and its companion amendment do not represent the base standard or EGV-013 as admitted until the admission authority resolves their status through the established governance process.

Catalog-specific entity definitions, lifecycle authority and remediation remain with the owning catalog repositories. Pilot findings SHALL be remediated through owner-governed changes in those repositories, not by weakening the central validator.
