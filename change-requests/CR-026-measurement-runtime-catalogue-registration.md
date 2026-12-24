# CR-026: Register measurement runtime catalogue

**Status:** Proposed  
**Owner:** Emmanuel A. Otchere  
**Date:** 2026-12-24  
**Register:** CR-013, version 14  
**Depends on:** CR-013; dea-metamodel CR-MET-027; dea-architecture-framework CR-AR-FMWK-21

## 1. Purpose

Register the newly created `technehub-labs/dea-catalog-measurements` repository in the organisation's authoritative catalogue portfolio register.

## 2. Registration

| Field | Value |
|---|---|
| Repository | `dea-catalog-measurements` |
| Catalogue identity | `urn:opendea:catalog:measurements` |
| Allocated entities | `dea:Measurement`, `dea:MeasurementObservation`, `dea:Baseline`, `dea:PerformanceTarget` |
| Observed state | `skeleton` |
| Canonical record count | 0 |
| Ratified date | 2026-12-24 |

The four entity allocations are sourced from the merged OpenDEAM CR-AR-FMWK-21 change. They remain `planned` in the root model. The catalogue scaffold and immutable-event projection receiver are merged, but the consumer allocation pointer, metamodel binding and record-admission controls are not yet qualified.

## 3. Governance boundaries

- The CR-013 register records repository existence, catalogue identity and the allocated entity set.
- OpenDEAM remains authoritative for allocation and lifecycle.
- The OpenDEA metamodel remains authoritative for normative entity contracts and `catalog_repo` bindings.
- Catalogue-owned records and admission status remain the responsibility of `dea-catalog-measurements`.
- Registration does not promote entity lifecycle, admit records or assert operational ingestion readiness.

## 4. Acceptance

1. Register version increments to 14 and snapshot date is 2026-12-24.
2. The new row contains the exact four allocated entities, state `skeleton` and canonical count 0.
3. Portfolio reconciliation and governance tests pass.
4. The changelog and this CR record the registration.
