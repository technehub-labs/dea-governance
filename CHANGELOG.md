# Changelog

## [Unreleased]

### CR-027: EcosystemActor catalogue portfolio registration

Registers `dea-catalog-ecosystem-actors` as `urn:opendea:catalog:ecosystem-actors`,
allocated to `dea:entity-ecosystem-actor`, with observed portfolio state
`skeleton` and zero canonical records. Registration follows the published
OpenDEAM v0.9.5 allocation and merged CR-EA-CAT-01/02 catalogue foundation and
receiver conformance. The root-model lifecycle remains `planned`; no records,
Party associations, or migration are authorized. Advances the portfolio
register from v14 to v15 (2026-12-29).

### CR-026: Register measurement runtime catalogue

Adds `dea-catalog-measurements` to the CR-013 catalogue portfolio register
with its four OpenDEAM-allocated runtime entities. Records the repository as
`skeleton` with zero canonical records; registration does not promote the
root-model lifecycle or claim runtime admission, pointer projection or
metamodel binding completion. Advances the register to v14 (2026-12-24).

All notable changes to this repository are documented here. Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Portfolio reconciliation accuracy

R2 now distinguishes an inaccessible private repository (GitHub 403/404 without repository access) from a confirmed missing repository, reporting the former as unverifiable rather than asserting non-existence. The portfolio register records private visibility for the two archived repositories whose contents are not available to the workflow token. R3 now reports an indeterminate state when a repository has entity YAML records but no standard `CATALOG.yaml`; it does not infer canonical admission from file presence. These cases remain warnings pending suitable access or owner-confirmed declaration and lifecycle semantics. Added regression tests for private-repository access classification.


### CR-024 implementation tranche

Adds stable canonical catalog identities to all 54 portfolio entries; an offline validator for exact five-key catalog references; immutable pinned/current snapshot verification; distinct historical-resolution and continued-use results; declaration adapters for single-file, multi-file and record-per-file catalogues; source-scan exclusions; and an owner-confirmed pin-manifest preflight. The preflight binds each canonical catalogue identity to the portfolio-owned repository, requires owner evidence for declaration authority and lifecycle semantics, and rejects mutable revisions and unsafe or duplicate snapshot paths. This remains an implementation and adoption tranche: production manifests, owner confirmations, reproducible pilot evidence and Agentic-Operation runtime-independence assurance remain outstanding.


### CR-024: Cross-Catalog Referential-Integrity Validator

Proposes the organisation-wide I-1 validator and reusable CI gate. Normative referenceability semantics include authoritative catalog admission state, catalog-specific declaration surfaces, source-surface boundaries, narrow relationship-id exemptions, and temporal semantics aligned to CR-025 / EGV-013. The implementation contract separates historical resolution against immutable pinned catalog revisions from current-state continued-use assessment; XREF-002/003/004 findings on later upstream states preserve rooted artifact identity. Pilot figures (7 catalogs, 12,231 entities, 16,724 references, 83 errors) are recorded as reported baseline pending reproducible governance-repository evidence with exact source revisions.

### CR-025: Catalog Reference Block Standard — EGV-013 Amendment

Proposes EGV-013 as an amendment to CR-012. Defines the exact five-key `catalog_ref` block (`catalog`, `pinned_version`, `entity_id`, `lifecycle_status`, `role`), controlled role vocabulary, canonical catalog identity, immutable version-to-revision evidence, lifecycle state as-of-pin, and the four temporal semantics: upstream change does not rewrite rooted identity; continued use is revalidated; references are one-way and embedded; validation resolves as-of-pin and runtimes do not resolve catalog references. CR-024 is the implementation companion. CR-012 and EGV-013 remain Proposed pending formal admission.

### CR-022F: Register v12 Amendment — Interlock, Skeleton-Advance and Visibility Refresh

Three strands recorded: (1) **skills<->roles interlock completed** (skills CR-DEA-SKL-02, PR #4): the roles catalog references 742 distinct skills; the 7-record gap was admitted through the owner's CR-DEA-SKL-01 pipeline (CSV renamed+extended to bulk-742, slice registry extended banking/health/public-sector) — skills row notes updated (742 records, interlock 742/742; still owner-pipeline-managed, all proposed). (2) **intangible-resources flips skeleton/0 -> populated/740**: the skeleton-advance wave admitted a 740-record SPDX/OSI license corpus (protection_type=license) and the canonical admission wave promoted it (CR-INR-CAT-02..05). (3) **visibility**: six of the eight R2 private-token findings are RESOLVED — the owner directed the flip-public for agent-foundry, infrastructure-components, integration-interfaces, ontologies, reference-architecture and solution-hub (2026-11-08 precedent); the two archived repos (permission-probe, taxonomy) reject PATCH while archived (no unarchive REST endpoint) and keep documented red-by-design R2 notes. Also recorded: the three IS-semantic-architecture repos (information-system-services, infrastructure-components, integration-interfaces) are duplicate-home candidates for entities whose canonical catalog_repo pointers resolve to api-contracts/application-components/platform-services — owner decision (archive/redirect/allocate) named as follow-up. Totals 34 populated / 20 skeleton of 54; register_version stays 12.

### CR-022E: Register v12 Amendment — Skeleton-Advance Register Refresh

The skeleton-advance wave admitted evidence-backed candidate corpora into six remaining kit skeletons and promoted them to the canonical slot; the register flips six rows skeleton -> populated with their canonical counts: change-initiatives 999 (World Bank project documents), ecosystem-platforms 103 (curated platform registry — honest-to-source size), experiments 1,200 (ClinicalTrials.gov), financial-resources 1,500 (NASDAQ Trader symbol directory), investment-initiatives 999 (World Bank project documents), strategic-objectives 180 (UN SDG goals + targets — honest-to-source size). Provenance ladders completed per record; published-document evidence citations preserved. Batch CRs that landed under numbers colliding with their series' foundation/groundwork CRs were renumbered by per-repo naming-correction CRs (CR-CHI-CAT-05, CR-EP-CAT-05, CR-EXP-CAT-05, CR-FR-CAT-06, CR-II-CAT-05; BC-01A precedent). Totals 33 populated / 21 skeleton of 54; register_version stays 12.

### CR-022D: Register v12 Amendment — Canonical-Admission Register Refresh

The population programme's canonical admission wave promoted the full candidate corpora to the canonical slot across nine programme repos; the register flips eight rows skeleton -> populated with their canonical counts and raises platform-services 500 -> 3,025 (2,525 programme ISS records + the 500 pre-existing owner PlatformService records): ai-ml-models 1,000, model-deployments 1,000, guardrails 1,196, event-streams 1,026, technology-radar 2,442, patterns 2,282, data-products 2,557, risk-register 2,716. Every promoted record completed its provenance ladder (candidate preserved -> corroborated -> reviewed -> canonical) with its published-document evidence citations preserved from admission — the abstraction's link to its evidence. Intake queues remain live for future submissions; queues stay admitted-closed (candidates 0). Totals 27 populated / 27 skeleton of 54; register_version stays 12.

### CR-022C: Register v12 Amendment — Population-Programme Observational Refresh

platform-services flips skeleton/0 -> populated/500: the owner had landed 500 PlatformService records (colon-form layout) that the pre-programme vendored regenerator never counted — the programme's v2.8.0 shard-aware re-vendor now counts them (CR-016 false-negative family, inverted direction). skills goes owner-active: the owner landed a 735-record Skill candidate corpus on main (CR-DEA-SKL-01, roles-style bulk ingestion) while the population programme was in flight; the programme's kit-bring-up PR was closed unmerged and skills came off programme scope (1,000 baseline not met there — owner's call). Programme candidate corpora (informational): guardrails 1,196, risk-register 2,716, technology-radar 2,442, patterns 2,282, data-products 2,557, model-deployments 1,000, platform-services 2,525, ai-ml-models 1,000, event-streams 1,026 — all candidate-state through the gated intake workflow, each repo also carrying the intake machinery + pin v2.8.0 + shard-aware toolchain re-vendor, with per-repo CR naming corrections (BC-01A precedent) where the driver's first pass missed the CR- prefix. Totals 19 populated / 35 skeleton of 54; register_version stays 12.

### CR-022B: Register v12 Amendment — Snapshot-Count Refresh and the Tenets Correction

Refreshes four rows against the 2026-11-12 recon (fresh census of all 77 synced clones) and corrects one materially wrong row. stakeholders canonical_count 11 -> 12 (owner work continued 2026-11-11: index reads canonical 12, retired 11 — all 11 v9-tranche records retired, 12 new actives); information-assets 7 -> 25 (advancement-programme growth never refreshed; index verified); metrics 4,428 -> 5 (v7's figure was corpus size; canonical = owner index admitted figure 5; corpus 4,433 = 5 admitted + 4,428 candidate); org-units notes corrected ('records present' was a survey false-positive — entities/ empty on main, index canonical 0). **Tenets corrected: populated/8 -> skeleton/0** — CR-TEN-02 (PR #5) delivered the entity-system gate only ("vacuously CONFORMANT (0 entities)"), kit PR #6 added an empty scaffold, the repo's index reads canonical: 0; the 8-record owner rewrite exists only on the unpushed local branch `local/tenets-owner-rewrite-wip`. The erroneous 8-canonical reading came from auditing the pre-migration local clone carrying that WIP (survey false-positive class, third instance). Named follow-up: metamodel CR-MET-016's dea:Tenet scaffold -> existing promotion cites the same erroneous observation and needs a correction CR (CR-MET-017 precedent); landing the tenets rewrite as a PR would re-validate it honestly. Totals: 18 populated / 36 skeleton of 54. register_version stays 12.

### CR-022A: Register v12 Amendment — Verification Findings Recording

Records what CR-022's post-merge verification surfaced (reconciler run 43220126714: 12 findings, all triaged). api-contracts row refreshes skeleton/0 -> populated/627: the owner's CR-API-CAT-02 (PR #3, merged 2026-11-12 15:58 +08:00) landed 627 canonical records between the v12 snapshot and the verification run — reconciler R3 correct, register stale. Eight newly-registered private repos (agent-foundry, infrastructure-components, integration-interfaces, ontologies, permission-probe, reference-architecture, solution-hub, taxonomy) get a documented red-by-design R2 note: the weekly workflow's default token cannot see org-private repos (404 indistinguishable from no-access); resolution is the owner's — flip-public (2026-11-08 precedent) or an org-read PAT in the workflow. Registering dea-catalog-references surfaced two new TRUE R5 findings (dea/application and media-types/application at 1,812 entries each, over the 800 shard trigger) — named follow-up: a references shard CR (CR-MET-024 recipe), joining the pre-existing roles 1,252 red-by-design. Post-amendment reconciler expectation: 11 findings, zero unexpected (8 R2 + 3 R5 documented). Totals restated: 19 populated / 35 skeleton of 54. register_version stays 12; no visibility, reconciler, or shard changes.

### CR-022: Register v12 — Repo Renames, Census Completion, Index-Truth Verdict

register_version 11 -> 12 (snapshot 2026-11-12). Two row keys renamed to the real org repo names (GitHub renames live; old names are redirects): dea-catalog-digital-business-service-factory -> dea-catalog-business-services, dea-catalog-processes -> dea-catalog-business-processes — the latter resolving the CR-013 §4 finding 1 canonical-home question (the renamed repo holds the 3,723-record corpus and the v0.5.0 release). Ten org catalog-named repositories newly registered per the CR-013 §5 maintenance rule, scope explicitly broadened to all catalog-named repos: agent-foundry, ontologies, reference-architecture, references, solution-hub, information-system-services (no catalog layout yet), infrastructure-components, integration-interfaces (empty on origin), taxonomy, permission-probe (archived; informational `archived: true` key documented in the header comment, unread by the reconciler). The processes row records the sweep's index-truth verdict with mechanical evidence (regenerate_catalog.py --check exit 0; state is a containment-slot axis vs CR-BP-34c record lifecycle where `active` is not in vocabulary; v0.5.0 tag -> CR-BP-30h carrier 3fdddb8c): index canonical: 3722 + record lifecycle_status: candidate is the truthful reading, NOT an inverted CR-SVC-016-family defect (CR-016 precedent). Catalogs section now alphabetical (renames would otherwise park business-* rows under "d"/"p"). Totals 44 -> 54 entries (18 populated / 36 skeleton). Lands AFTER metamodel CR-MET-022 so reconciler R1 never sees an unregistered pointer (CR-017 window precedent).

### CR-021: Org-Wide Pin-Truth Audit (Reconciler R6)

The reconciler gains R6: every registered repo's CI workflows are scanned (same tree fetch as R5; file bodies off the raw route) and every `technehub-labs/dea-metaframework` checkout ref is verified against the real tag set; a release-tag pin that does not exist is a FAIL finding (the 404 class: 2026-11-11 a consumer pinned v2.8.0 before the release was cut and 404'd org-visibly until the tag landed), a checkout naming the upstream without a release-tag ref prints a floating-pin watch. Extraction is step-scoped (CST-013 semantics; root-model allocation pins never mistaken) in a pure 5-test function (registers/test_reconcile_pins.py). First live run: 0 R6 findings (all pins resolve, including stakeholders' v2.8.0 post-release-cut), 1 floating-pin watch (dea-catalog-organizational-units); R1..R5 unchanged (roles finding, metrics watch, R3 green on register v11). PR-time counterpart: metaframework CR-CATALOG-STRUCT-13 `pins-resolve` job. Tag list fetched once per run; transport failures warn-and-skip.

### CR-020: Business Services Populated (Register v11)

The DBSF register row reconciles to the observed truth: dea-catalog-digital-business-service-factory -> state populated, canonical_count 535; register_version 10 -> 11. The skeleton reading was green only against a lying index: the services repo's vendored regenerator probed the colon-form entity yaml name while every record file is hyphen-form, so all 535 CR-SVC-004-admitted canonical records classified candidate. dea-catalog-business-services CR-SVC-016 re-vendors the v2.7.0 regenerator (hyphen-form infer_state repair, the stakeholders CR-CATALOG-STRUCT-12 defect family), the index now reads canonical 535 / candidates 0, and the same CR's shard move cleared the repo's two R5 watch findings (entities 536 -> 25 entries, queue 518 -> 24). Lands after CR-SVC-016; naming-drift reconciliation remains the CR-013 section 6 follow-up. Reconciler: 0 findings for this repo's rows.

### CR-019: Org-Wide Directory-Size Audit (Reconciler R5)

The reconciler gains R5: every registered repo's recursive git tree is censused per directory (files + subdirectories, exactly what a GitHub listing shows) and any directory at or over 800 entries (the entity-storage-layout §4 shard trigger; GitHub truncates listings at 1,000) is a FAIL finding; 500+ entries print a non-failing watch line. Register-driven scope (bespoke-index repos audited too), tracked content only, truncated-tree payloads warn-and-skip rather than fire. Counting lives in a pure function with the reconciler's first unit tests (registers/test_reconcile_directory_counts.py, new reconciler-units CI job); the pre-merge regression the tests pin: counting the trees API's explicit `tree` objects double-counts every directory (536 reported as 1,071). First live run (2026-11-10): 1 finding (dea-catalog-roles entities/v1-alpha at 1,252, over the cap), 3 watch (business-services entities 536 / queue 518, metrics c/ 604); R1..R4 clean. Weekly counterpart to the metaframework's CST-017 (CR-CATALOG-STRUCT-11). Register v10: metrics entry's stale "root-position records" clause repaired (CR-MET-024 named follow-up); no observational field changed.

### CR-018: Stakeholders Populated (Register v9)

The Stakeholders catalog advanced to an active, enriched state under the owner's 2026-11-08 directive: first canonical tranche of 11 records — 3 organisation/governance/community capacities (GitHub Inc. as platform supplier, the OSS community, the owner's governing-board capacity) + 8 regulators one-to-one with the regulations catalog's eight active records (7 `enforces` + PCI SSC's `publishes`) — behind a population contract (`docs/FOUNDATIONS.md`, `docs/RECORD-STANDARD.md`, candidate register with honest zeros) and a foundation modernization (OpenDEAM v0.9.0 pin, metamodel v1.0.0 schema projection, regenerator re-vendored with the hyphen-form infer_state fix — resolving the steward_note's exposure; its "records present" clause recorded as inaccurate). Register row `dea-catalog-stakeholders` -> `state: populated`, `canonical_count: 11`; `register_version` 8 -> 9; snapshot 2026-11-08. Lifecycle mirrors promoted root-model CR-AR-FMWK-16 (v0.9.1) + metamodel CR-MET-021. Reconciler Findings: 0.

### Understanding OpenDEA: A Plain-Language Guide

New `docs/understanding-opendea.md`: a non-technical guide to the entity system. Explains the information family (Business Object -> Information Model -> Data Entity -> Information Asset, with Information Class as the overlay), the commercial decomposition chain (Agreement -> Offering -> Product -> Service -> Resource -> Entity), the other entity families, the evidence ladder, and the key org-wide numbers. Written for both technical and non-technical audiences.


### CR-017: Information Model Catalog Registration (Register v8)

Registers dea-catalog-information-models (44th entry; entities [dea:InformationModel]; state skeleton) - the conceptual/logical-blueprint entity of the information family, directed by the owner and allocated in the root model (CR-AR-FMWK-15, v0.9.0). Lands in the window before metamodel CR-MET-019 so reconciler R1 never sees an unregistered catalog_repo. Reconciler verified Findings: 0.

### CR-016: Metrics Undercount Correction and Reconciler v2

The owner challenged CR-015's 4,019 org total and was right: the metrics index is 4 MB and the contents API returns no body over 1 MB, so every index-based observation read metrics as empty. Corrected: dea-catalog-metrics populated with 4,428 records (bespoke index; owner split 5 admitted / 4,423 candidate), roles confirmed as a 1,252-record corpus under a bespoke schema; org-wide record census 9,699 under org-standard machinery. Reconciler v2: size-safe index reads (raw first, git-blobs fallback), bespoke-schema census cross-check, unreadable-index findings instead of silent zeros. PerformanceMetric lifecycle 'existing' vindicated; the stale-existing family shrinks to dbsf's two entities. Standing-report addendum landed.

### CR-015: Org-Wide Catalog Standing Survey

docs/reports/CATALOG-STANDING-2026-10-31.md: all 43 registered catalogs observed mechanically - 13 populated carrying 4,019 canonical records; 25 skeletons (18 with the advancement-programme kit); 5 bespoke/pre-index layouts; 0 missing; 0 open candidate investigations (capabilities candidate register closed under CR-DEA-BC-68). Register v6: capabilities 29 -> 40 canonical, index: bespoke flags extended to the four remaining pre-index repos, snapshot 2026-10-31. Reconciler R1-R4 verified Findings: 0.

### Register v5: business-capabilities correction + infer_state exposure notes

dea-catalog-business-capabilities corrected to populated (29 canonical / 3 candidates / 0 retired): the 0-canonical count behind registers v1-v4 was an upstream toolchain defect (the catalog's vendored regenerator misclassified all hyphen-named canonical records as candidates since the mv1 id migration; fixed dea-metaframework PR #58, corrected dea-catalog-business-capabilities CR-DEA-BC-61). Five owner-active repos receive steward notes flagging possible exposure to the same misclassification family; their index refreshes remain the owner's call. Verified Findings: 0 online.

### Register refresh v4 (advancement programme closure)

Waves 2-4 recorded: 18 foundation-advanced kits (guardrails, strategic-objectives, risk-register, event-streams, change/investment-initiatives, journey-touchpoints, ecosystem-platforms, platform-services, api-contracts, patterns, technology-radar, ai-ml-models, experiments, model-deployments, signals, digital-identities, data-products + tenets-superseded note), 3 creations (financial/intangible/physical-resources), tenets corrected to populated (owner-side CR-TEN series, index bespoke), six owner-active repos steward-noted. Verified Findings: 0 online.

### Register refresh v3 + reconciler hardening (Wave 1 boundary)

Register: data-entities populated (9), controls populated (20), regulations populated (8), knowledge-assets created + populated (8), concepts corrected to populated (29; bespoke pre-index layout, `index: bespoke` stewarded-state flag), processes refreshed at v2 (3,722). Reconciler: `_get` retries (the GitHub API intermittently fails single-flight reads - a finding must never fire on a transport flake); R3 skips `index: bespoke` entries until they adopt the CATALOG.yaml discipline. Verified Findings: 0 online.

### CR-014: Org-Level Portfolio Reconciliation CI

`registers/reconcile_portfolio.py` + weekly workflow: the CR-013 register is reconciled against the metamodel allocations and GitHub reality (R1-R4), failing on drift. Basic repository CI (parse + authorship) added - the governance repo's first. First reconciler run detected real drift within 48 hours of the manual snapshot: dea-catalog-processes is populated (3,722 canonical), not skeleton; register refreshed to v2 (2026-11-02).

### CR-013: Catalog Portfolio and Ownership Register

Establishes `registers/catalog-portfolio.yaml` covering all 43 catalog repositories named by metamodel `catalog_repo` values (entity allocations, observed state at the 2026-10-30 audit, ratification dates). Ratifies `dea-catalog-information-assets` at creation; names the naming-drift (processes, services) and stale-existing (BusinessService, SolutionComponent, PerformanceMetric) follow-ups; adds the register maintenance rule for future catalog creations. Companion to metamodel CR-MET-014.

### DEA-ID-000: General Entity System Foundation Paper

Landing of the OpenDEA entity-system foundation paper in `docs/design/entity-system-foundation.md`. The architectural philosophy, 5-concern taxonomy (identity / semantics / relationships / lifecycle / conformance), authority model (Architecture Framework → ECF/Metamodel → General Entity System → Catalogs), 7-workstream taxonomy, 4-phase adoption programme. The paper is the philosophical foundation for the entity-system programme; CR-012 is the normative CR that operationalises it. No entity, schema, or id changes; the foundation paper is advisory.

### CR-012: Org-Wide General Entity Governance Standard (renumbered from CR-DEA-ID-001)

The org-wide normative CR establishing the 12 EGV-001..012 requirements for entity governance across the `technehub-labs/*` portfolio. 8 deliverables + 6 implementation stages. The standard applies to all OpenDEA foundation models, reference catalogs, schemas, specifications, tooling, validation pipelines, and derived architectural assets. Adoption by individual catalog repos happens through scoped adoption CRs (the `CR-BP-121` series in dea-catalog-processes is the pilot; T7 in the umbrella programme is the cross-repo cascade). No entity, schema, or id changes; the standard is the normative foundation.


## 2026-12-22 — CR-024 declaration adapters and scan policy

- Added per-catalogue declaration adapters for non-standard authoritative index files and field layouts, with snapshot-root path containment.
- Added manifest-governed consumer scan extensions, exact path exclusions and glob exclusions; unsafe absolute and parent-traversal exclusions are rejected.
- Added unit coverage for bespoke index resolution, authoritative admission-field precedence through adapters, source exclusions and exclusion-path safety.
- Documented adapter ownership and narrow exclusion policy; extended the example pin manifest.


## 2026-12-23 — CR-024 multi-file declaration adapters

- Extended declaration adapters to read multiple authoritative index files or one-record-per-file entity declarations, including dotted lifecycle field paths.
- Added snapshot containment, no-match and duplicate-entity safeguards for multi-file declarations.
- Added tests for hierarchical domain indexes, record-file catalogues, nested lifecycle fields, duplicate IDs and glob path traversal.
- Inspected current bespoke-index portfolio entries and documented observed adapter candidates for Information System Components, Concepts and System Functions.
- Distinguished current standard CATALOG.yaml surfaces from stale bespoke register labels, and documented unresolved Performance Metric lifecycle semantics and empty/skeleton catalogues rather than inventing production-referenceable states.
- Added illustrative adapter configurations; no owner pin manifests or unverified commit pins were created.


## 2026-12-23 — Concepts adoption qualification

- Recorded the Concept catalogue owner's CR-CON-08 confirmation in the central CR-024 adoption register, including the record-per-file declaration glob, canonical `id`, nested `lifecycle.status`, and `admission_field: null`.
- Linked the durable owner attestation and recorded the merged `main` SHA as an unreleased reproducibility baseline, not a production release or approved pin.
- Kept the operational pin pair empty pending explicit owner approval of historical and current version labels and immutable revisions.
- Updated the validator and pin-manifest guidance to distinguish owner-confirmed adapter semantics from production pin approval.

## 2026-12-23 — Integration Interfaces adoption qualification

- Recorded the catalogue owner's confirmation of the authoritative one-record-per-file declaration surface, canonical identifier field, lifecycle field and separate approval-status field.
- Recorded the observed current main commit as source evidence without treating it as an owner-approved production version pin.
- Added an independent approval-field adapter and conjunctive lifecycle/approval eligibility checks. Approval no longer overwrites record lifecycle.
- Added regression coverage for the confirmed lifecycle/approval matrix, missing approval values and record-file field extraction.
- Kept operational pin preflight blocked pending owner approval of both historical and current immutable version/commit pairs; no release label or historical pin was invented.


## 2026-12-23 — Information System Services adoption qualification

- Recorded the ISS owner's confirmation of the authoritative one-record-per-file declaration surface, canonical `id`, lifecycle field, and separate governance approval field.
- Corrected the ISS adapter candidate to use `admission_field: null` and `approval_field: governance.approval_status`; approval must not overwrite lifecycle.
- Added ISS-specific regression tests for active/approved eligibility, active/unapproved rejection, deprecated/approved rejection, and current approval change as a continued-use revalidation signal.
- Recorded the owner-confirmed historical source SHA and the observed current main SHA separately. The current observation is not represented as an approved pin.
- Kept operational pin preflight blocked pending owner approval of immutable version labels and the current revision.


## 2026-12-23 — System Functions adoption qualification

- Recorded the Information System Function domain owner's confirmation, evidence thread, lifecycle semantics and absence of a separate admission field.
- Replaced the broad domain-index glob candidate with a root-index-enumerated adapter; only domain indexes named by the authoritative root index are read.
- Added snapshot-root containment, empty-index, missing-file, duplicate-path and path-traversal safeguards, plus tests that prove unlisted directories are excluded.
- Recorded the owner-approved `v1-alpha/index-1.3` revision and kept planning/design-time resolution distinct from production referenceability.
- Preserved the Concepts, Integration Interfaces and Information System Services adoption records and their independent validation behavior.


## 2026-12-23 — Information System Components adoption qualification

- Recorded the owner-confirmed record-per-file declaration surface for Information System Components, correcting the earlier index-based candidate adapter.
- Recorded the canonical `id`, `status` lifecycle vocabulary, active-only new-reference policy, and separate catalogue admission/conformance gates.
- Recorded the post-CR-IS-CAT-02G merge SHA `8a688a168b3e5c7ba244801d186eb0dfc408aaa4` as the owner-selected immutable consumer pin, while retaining the requirement for an approved traceability version label and current comparison pair.
- Documented the 1,043-record index reconciliation and clarified that partial outgoing relationship coverage does not resolve forward references or by itself disqualify an otherwise eligible target record.


## 2026-12-23 — Information System Components snapshot pair approval

- Owner-approved `snapshot-2026-12-23` as a governance traceability label for the immutable CR-IS-CAT-02G baseline `8a688a168b3e5c7ba244801d186eb0dfc408aaa4`.
- Set the same approved snapshot as historical pin and current comparison because it was the latest `main` commit observed at approval time.
- Explicitly clarified that the label is not a published release, semantic version or Git tag; subsequent revisions require a fresh owner-approved label and SHA.


## 2026-12-23 — Performance Metrics CR-024 owner adoption

- Recorded the owner-confirmed `CATALOG.yaml` → `catalog.entities` registry projection, authoritative sharded entity records, canonical `id`, and `lifecycle_status` lifecycle/admission field.
- Recorded the CR-MET-025 decision: `admitted` is eligible for consideration in new references subject to consumer-specific conformance gates; `candidate` is excluded. No separate admission or approval field exists.
- Approved the immutable CR-MET-025 SHA `998808e4f2e614a28c907c88c383abc40e226476` as both historical and current comparison for initial adoption under governance-only label `snapshot-2026-12-23`; this is not a published release.
- Added `admitted` to the validator's production-referenceable lifecycle values and regression tests proving `admitted` acceptance and `candidate` rejection.
