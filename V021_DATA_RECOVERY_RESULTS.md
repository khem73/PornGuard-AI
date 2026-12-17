# PornGuard AI v0.21 — Data Recovery Results

Date: 17 December 2026

## Backup and restore (VERIFIED at unit level)

- Valid backup restore: VERIFIED.
- Invalid JSON: VERIFIED rejected.
- Unsupported schema version: VERIFIED rejected.
- Public-suffix allowlist entry: VERIFIED rejected.
- Duplicate entries: VERIFIED de-duplicated.
- Over 200 entries: VERIFIED rejected.
- Invalid values: VERIFIED rejected.
- Unknown fields: VERIFIED rejected.

## Rollback (VERIFIED in code)

- Previous settings retained during restore.
- Rule refresh failure triggers rollback.
- Failed restore does not report success.

## Failure injection (PARTIALLY VERIFIED)

- Controlled failures during restore were reviewed in code.
- Browser-level natural failures (storage/DNR) were not separately injected in this phase.
- Concurrent import/restore races: documented as a limitation.

## Cross-profile round trip (PARTIALLY VERIFIED)

- Unit round trip is VERIFIED.
- Full two-profile Edge round trip is PARTIALLY VERIFIED.