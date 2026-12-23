# Integration Interfaces CR-024 pin decision

**Decision date:** 2026-12-23  
**Catalogue:** `technehub-labs/dea-catalog-integration-interfaces`  
**Canonical catalogue identity:** `urn:opendea:catalog:integration-interfaces`

## Historical baseline

The first operational baseline is the owner-confirmed source revision
`814d17c1825abc6c7adbc7f729aef85db91013a3`. The same revision is used for
both the initial `pinned` and `current` snapshots.

This is a deliberate bootstrap baseline, not a claim that an earlier
owner-approved release or historical pin exists. The repository has no
published release tag. The `v1-alpha` path segment is the entity-record layout
namespace and must not be interpreted as a catalogue release version.

Using one exact revision for both temporal views establishes an auditable
starting point without fabricating a prior version. The first subsequent
source revision approved for continued use will advance `current` only.
The original `pinned` baseline remains fixed unless an explicit governance
decision authorises re-baselining.

## Version-label convention

Operational catalogue version labels use:

```text
git-<full-40-character-commit-sha>
```

For this baseline the label is
`git-814d17c1825abc6c7adbc7f729aef85db91013a3`.

The label is a deterministic human-readable alias for the immutable Git
revision. It is not a Git tag, semantic version, branch name, release, or
record-layout namespace. The full commit SHA remains the authoritative
revision identity; consumers must pin both the label and full SHA in their
reference blocks and operational manifest.

## Authoritative declaration adapter

The owner-confirmed declaration surface is one record per file:

```yaml
declaration:
  records_glob: entities/v1-alpha/interfaces/*/*/interface.yaml
  id_field: id
  lifecycle_field: lifecycle_status
  admission_field: null
  approval_field: governance.approval_status
```

Lifecycle and approval are independent fields. Supported values are
`proposed`, `planned`, `active`, `deprecated`, `retired` for lifecycle
and `proposed`, `under_review`, `approved` for approval. Every supported
cross-combination is a conformant record state; only `active/approved` is
eligible for new production references.

The pinned snapshot contains 627 unique records, all `active/proposed`.
These resolve as catalogue identities but are not production-referenceable.
The real-record probe therefore expects XREF-003 while preserving historical
resolution and rooted identity.

## Operational files

- `registers/catalog-reference-adoption.yaml` records the owner evidence,
  bootstrap decision, and approved immutable revision pair.
- `registers/catalog-reference-pins.yaml` is the operational pin manifest.
- `registers/snapshots/integration-interfaces-pinned` and
  `registers/snapshots/integration-interfaces-current` are generated,
  detached Git checkouts. They are not hand-maintained catalogue copies.

Snapshot preparation fetches the exact full SHA and verifies checkout HEAD.
The offline validator then reads those local immutable checkouts; it does not
resolve mutable branches or make runtime network requests.
