# CR-023: Register v13 — Canonicalisation Programme Snapshot (2026-12-06)

| Field | Value |
|---|---|
| CR id | CR-023 |
| Owner | Emmanuel A. Otchere |
| Author | Emmanuel A. Otchere |
| **Reviewer** | Emmanuel A. Otchere |
| Status | Proposed |
| Date | 2026-12-06 |
| Scope | registers/catalog-portfolio.yaml (v12 -> v13), change-requests/, CHANGELOG.md |
| Related | dea-metamodel CR-MET-023 (merged first — R1 ordering law), CR-022F (dual-home finding — closed by re-allocation), CR-013 §5 maintenance rule |

## Objective

Refresh the portfolio register to the post-canonicalisation state:
register_version 13, snapshot 2026-12-06, the CR-022F dual-home finding
closed by re-allocation, and the wave's admissions recorded.

## Row changes

| Repo | Change |
|---|---|
| skills | populated / 742 (CR-DEA-SKL-03 canonical admission wave) |
| roles | canonical_count 1 -> 1,252 (CR-DEA-ROL-25 bulk E5 admission; corpus already shard-clean via CR-DEA-ROL-24) |
| metrics | canonical_count 5 -> 4,407 (CR-MET-025; 26 contested non-representatives remain candidates per the axis model) |
| physical-resources | populated / 2,137 (CR-PHR-CAT-02 corpus + CR-PHR-CAT-03 admission; UNSPSC v24 goods) |
| journey-touchpoints | populated / 142 (CR-JT-CAT-02 corpus + CR-JT-CAT-03 admission; published channel x stage compositions) |
| application-components | populated / 884 (CR-IS-CAT-02C-P6 vendor-neutral archetype tranche; bespoke index; TMF sources excluded per owner directive) |
| api-contracts | entities -> [dea:API] (IntegrationInterface re-allocated) |
| platform-services | entities -> [dea:PlatformService] (InformationSystemService re-allocated) |
| information-system-services | entities [dea:InformationSystemService]; populated / 623, index: bespoke (CR-IS-CAT-03F; metamodel CR-MET-023) |
| infrastructure-components | entities [dea:InfrastructureComponent]; skeleton / 0 (kit bootstrap CR-IFC-CAT-01 landed this programme; IFC-record migration from application-components named follow-up CR-IS-CAT-02-IFC) |
| integration-interfaces | entities [dea:IntegrationInterface]; populated / 627, index: bespoke (CR-IS-CAT-04C; metamodel CR-MET-023) |

## Dual-home finding: CLOSED

CR-022F's finding is resolved by re-allocation (owner decision): the
census proved the three IS-semantic-architecture repositories hold
complementary entity-typed records in their own id namespaces (not
copies), the metamodel pointers moved (CR-MET-023, merged first), the
repos recorded their registration (CR-IS-CAT-03F/04C, CR-IFC-CAT-01)
and this register completes the chain. The 2026-11-16 R2 flip-public
notes for agent-foundry/infrastructure-components/integration-interfaces
remain resolved.

## Also recorded in this programme (not register-row changes)

- Entity dossier scaffolds landed additively in digital-identities,
  signals, tenets, organizational-units, blueprints, concepts and the
  infrastructure-components bootstrap (Wave 4; the scaffold rule of the
  canonicalisation programme).
- organizational-units R6 pin-truth watch cleared: the metaframework
  checkout pinned to release tag v2.8.0 (CST-013/014 repair, PR #13 of
  that repo).

## Verification

1. `reconcile_portfolio.py` (offline R1/R4 against metamodel main post
   CR-MET-023): **0 findings**.
2. R2/R3/R5/R6 run in the weekly scheduled pass (token-gated);
   expected state noted per row above.
3. `pytest registers/ -q` green.

## NOT-List

- Does NOT re-number or re-name any row (v12 renames stand).
- Does NOT change the reconciler or its checks.
- Does NOT register new repos (all 54 rows exist; this is a state
  refresh).
