# CR-027: EcosystemActor Catalogue Portfolio Registration

| Field | Value |
|---|---|
| CR id | CR-027 |
| Owner | Emmanuel A. Otchere |
| Status | Proposed — registration change |
| Date | 2026-12-29 |
| Scope | `registers/catalog-portfolio.yaml`, `change-requests/README.md`, `CHANGELOG.md` |
| Depends on | Root-model CR-AR-FMWK-22; catalogue CR-EA-CAT-01; receiver/conformance CR-EA-CAT-02 |
| Evidence | [OpenDEAM allocation PR #47](https://github.com/technehub-labs/dea-architecture-framework/pull/47); [catalogue foundation PR #1](https://github.com/technehub-labs/dea-catalog-ecosystem-actors/pull/1); [receiver/conformance PR #2](https://github.com/technehub-labs/dea-catalog-ecosystem-actors/pull/2) |

## 1. Objective

Register the dedicated EcosystemActor catalogue in the authoritative CR-013 portfolio register after the root-model allocation, repository foundation, receiver installation and empty-catalogue conformance implementation have landed.

## 2. Registration

Add the following portfolio identity and allocation:

- Repository: `technehub-labs/dea-catalog-ecosystem-actors`
- Canonical catalogue ID: `urn:opendea:catalog:ecosystem-actors`
- Allocated entity: `dea:entity-ecosystem-actor`
- Observed portfolio state: `skeleton`
- Canonical record count: `0`
- Ratified/registered: `2026-12-29`

The receiver's immutable upstream pins are OpenDEAM v0.9.5 at `07f11ff358453f155300a21047746c07d594213e`, dea-metamodel v1.0.0 and dea-metaframework v2.8.0. The allocation remains L1 / `L1-external-parties` and its root-model lifecycle remains `planned`.

## 3. Semantics and controls

- Portfolio `state: skeleton` describes the observed repository posture; it does not promote or override the root-model entity lifecycle.
- `canonical_count: 0` records the verified empty-catalogue posture at this registration snapshot.
- The EcosystemActor catalogue remains distinct from Actors, Stakeholders and EcosystemPlatforms.
- No candidate or canonical EcosystemActor record is admitted by this registration.
- No Party identity, Actor/Stakeholder association, Value Stream served-party/performer mapping, migration, or cutover is authorized.
- CR-024 consumer adoption and pin-manifest enrollment are separate decisions. This portfolio registration does not claim owner-confirmed consumer declarations or production referenceability.

## 4. Acceptance criteria

- [x] Root-model allocation is published in OpenDEAM v0.9.5.
- [x] Catalogue foundation CR-EA-CAT-01 is merged.
- [x] Receiver/conformance CR-EA-CAT-02 is merged and its workflows are green.
- [ ] Portfolio registration is merged and governance CI/reconciliation is green.
- [ ] Governance issue #76 is updated with the completed registration evidence.

## 5. Non-goals

This CR does not change the metamodel, root-model allocation, catalogue schema, entity lifecycle, CR-024 adoption register, operational pin manifest, or any entity records. Record population requires a separate evidence-based change request and owner review.
