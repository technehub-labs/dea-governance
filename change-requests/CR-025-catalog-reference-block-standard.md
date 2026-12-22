# CR-025: Catalog Reference Block Standard — EGV-013 Amendment

| Field | Value |
|---|---|
| CR id | CR-025 |
| Owner | Emmanuel A. Otchere |
| Author | TechNeHub Labs — prepared with AI assistance under owner direction; owner review required before merge |
| Reviewer | Emmanuel A. Otchere (pending) |
| Status | Proposed |
| Date | 2026-12-22 |
| Scope | CR-012 (EGV-013), change-requests/README.md, CHANGELOG.md |
| Amends | CR-012 — Org-Wide General Entity Governance Standard |
| Related | CR-024 — Cross-Catalog Referential-Integrity Validator; CR-021 — Org-Wide Pin-Truth Audit; AO-ATP-004 / Agentic-Operation agent-conformance |

## 1. Objective

Amend CR-012 by adding EGV-013, a normative catalog-reference contract for references from a governed artifact to an entity owned by another catalog. The contract makes cross-catalog references explicit, version-pinned, lifecycle-aware, semantically qualified and temporally stable.

This CR defines the reference contract. CR-024 supplies the reusable validation implementation and enforcement workflow. Neither filing transfers ownership of target entity definitions from their authoritative catalogs.

## 2. Proposed normative requirement — EGV-013

### EGV-013: Catalog Reference Block

Any reference from a governed artifact to an entity owned by a different catalog SHALL be represented by an embedded `catalog_ref` block containing exactly the following five required keys:

| Key | Type | Normative meaning |
|---|---|---|
| `catalog` | string | Canonical identity of the target-owning catalog, mapped through the authoritative portfolio register to its repository and catalog surface. A GitHub repository slug is not, by itself, the catalog identity. |
| `pinned_version` | string | The declared release/version of the target-owning catalog at the reference baseline. It SHALL resolve reproducibly to an immutable source revision. |
| `entity_id` | string | The canonical identifier of the referenced entity, in the identifier scheme governed by its owning catalog and the applicable identity policy. |
| `lifecycle_status` | string | The target's authoritative lifecycle state at the pinned reference baseline. It is an as-of-pin assertion, not a consumer-controlled current-state override. |
| `role` | string | The governed semantic purpose for which the target is referenced. It SHALL use the controlled vocabulary below. |

The block SHALL contain these five keys and no additional keys. A consumer SHALL NOT substitute an unstructured identifier string for a cross-catalog reference block.

#### 2.1 Reference role vocabulary

The initial controlled role vocabulary is:

`skill`, `capability`, `process`, `data`, `information`, `interface`, `component`, `guardrail`, `model`, `assessment`.

A role value SHALL express the semantic purpose of the reference, not the target's lifecycle, execution status, or owning catalog. New role values or changes to their definitions require a governed amendment; consumers SHALL NOT create local competing vocabularies.

#### 2.2 Ownership and lifecycle authority

The `catalog` value SHALL identify the authoritative owning catalog. The portfolio register maps that catalog identity to its repository and authoritative catalog surface. Repository renames or redirects SHALL NOT silently change catalog identity.

The referenced entity SHALL exist in the exact pinned catalog revision. The declared `lifecycle_status` SHALL agree with the authoritative state at that revision, applying the owning catalog's approved admission/index semantics. A consumer SHALL NOT promote, downgrade, or otherwise override the target's lifecycle state in its reference block.

A target that is retired or deprecated at the pinned baseline is not referenceable for new production-bound references. A planned, candidate, proposed, draft, in-review or research-state target is not production-referenceable unless an explicitly governed non-production context permits it. Such a context does not convert the target into an admitted production dependency.

#### 2.3 Immutable pin semantics

The `pinned_version` SHALL identify a published catalog version and resolve to an immutable source revision (for example, a verified Git commit). A floating branch, mutable tag, default-branch name, or unverified version label is not a sufficient pin.

The version-to-revision resolution evidence SHALL be reproducible and retained with validation evidence. The five-key block remains the portable reference contract; immutable revision evidence may be held by the governed pin/validation register and SHALL NOT be added as an extra key to the block.

#### 2.4 Temporal semantics — identity in time

A reference block is a historical assertion embedded in the referencing artifact. It records the target catalog, pinned version, entity identity, lifecycle state and semantic role applicable at the artifact's rooted reference baseline.

1. **Upstream change does not retroactively invalidate the referencing artifact's rooted identity.** A later catalog revision, lifecycle transition, retirement, rename or re-identification upstream SHALL NOT rewrite or retroactively invalidate the identity of a referencing artifact whose identity and content provenance were already rooted. The original embedded reference remains part of that artifact's traceable history.
2. **Upstream change triggers re-validation of continued use, not identity breakage.** A later upstream change SHALL trigger assessment of whether continued use remains admissible. CR-024 signals XREF-002, XREF-003 and XREF-004 identify relevant lifecycle and pin-change conditions. Such findings are re-validation signals and may require recertification or a controlled migration; they are not, by themselves, defects in the historical rooted identity.
3. **References are one-way and embedded.** The reference block SHALL travel within the referencing artifact. Owning catalogs SHALL NOT maintain authoritative back-references to consuming artifacts. Discovery of consumers is performed by scanning the consuming artifacts and their evidence, not by introducing reverse dependencies into the target catalog. No hard dependency link is established in either direction.
4. **Resolution is as-of-pin; runtimes never resolve catalog references.** Authoring-time and conformance validation SHALL resolve the reference against the immutable catalog revision identified by the pin. A deployed runtime SHALL NOT resolve catalog references or depend on live catalog availability. Upstream catalog change or outage therefore SHALL NOT, by itself, affect an already deployed agent's execution. Runtime security, revocation, deployment and emergency-stop controls remain separate governed mechanisms.

#### 2.5 Relationship to CR-024

CR-024 implements the machine-verifiable controls for EGV-013. Its referenceability semantics SHALL include the temporal distinction between:

- historical resolution against the pinned catalog revision;
- subsequent upstream-state observation; and
- continued-use re-validation.

XREF-002, XREF-003 and XREF-004 findings against a later upstream state SHALL NOT be reported as retroactive corruption of the referencing artifact's rooted identity. XREF-004 SHALL identify pin drift/revalidation need while preserving the historical as-of-pin result.

CR-024 SHALL not introduce catalog-maintained back-reference registries or runtime catalog-resolution behaviour. Any derived consumer index must remain non-authoritative evidence generated by scanning referencing artifacts.

## 3. Compatibility and migration

Existing cross-catalog references SHALL be inventoried and migrated through controlled, owner-reviewed changes. A migration SHALL preserve the identity and historical provenance of the referencing artifact.

A reference that cannot yet satisfy the five-key contract SHALL be reported as non-conformant or placed under an explicitly governed, bounded migration disposition. Missing targets, unverified pins and invented lifecycle assertions SHALL NOT be hidden by permissive defaults or converted into valid production references.

Forward references to entities not yet admitted require an explicit, governed pending-admission disposition outside the conformant production reference block. They SHALL NOT fabricate an authoritative `lifecycle_status` or be treated as resolved historical references.

## 4. Acceptance criteria

- [ ] CR-012 contains EGV-013 with the normative contract and temporal semantics in this CR.
- [ ] The five-key block and controlled role vocabulary are machine-verifiable.
- [ ] Catalog identity is resolved through the authoritative portfolio register, independently of repository slug.
- [ ] A declared catalog version resolves reproducibly to an immutable source revision.
- [ ] Lifecycle status is checked against the pinned revision and owning catalog's admission semantics.
- [ ] Historical resolution and continued-use re-validation are distinct results.
- [ ] XREF-002/003/004 findings against later upstream state preserve the historical rooted identity.
- [ ] No authoritative catalog back-reference or runtime catalog-resolution dependency is introduced.
- [ ] CR-024's implementation and tests demonstrate conformance to EGV-013.
- [ ] Migration and exceptions are owner-governed, bounded and auditable.

## 5. Governance and status

This CR is a proposed amendment to CR-012. The governance register currently records CR-012 as Proposed; this filing does not represent CR-012 or EGV-013 as admitted merely because the amendment text is present or merged as a proposal. The admission authority SHALL resolve the status of the base standard and this amendment through the repository's established governance process.

Upon approval, CR-012's normative text and its register/changelog representation SHALL be treated as the authoritative consolidated standard. CR-025 remains the traceable amendment record.

## 6. Non-goals

This CR does not define target catalog entity semantics, transfer catalog ownership, create reverse dependency management, require runtime catalog access, or prescribe runtime emergency revocation. It does not make a later upstream state rewrite the historical identity of a previously rooted referencing artifact.
