# PornGuard AI v0.18 — Settings Backup Specification

Status: Implemented in V019. See V019_SETTINGS_BACKUP_IMPLEMENTATION.md.

## Backup contents

- Custom blocklist entries
- Allowlist entries
- Protection preferences
- User-facing settings

## Excluded contents

- Browsing history
- Image data
- Runtime caches
- Temporary scan state
- Bundled rules
- Model files

## Schema

Versioned JSON with a `schemaVersion` field. Restore validates the full backup before applying it. Malformed or unsupported versions are rejected. Existing settings are preserved if restore fails.

## Recommendation

Implement export first, then restore after storage consistency tests.