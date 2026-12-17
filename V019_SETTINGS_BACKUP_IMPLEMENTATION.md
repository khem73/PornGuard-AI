# PornGuard AI v019 — Settings Backup Implementation

## Schema

Version 1 JSON:

- schemaVersion
- exportedAt
- extensionVersion
- settings (allowlisted fields only)

## Supported settings

All keys in DEFAULTS, including customBlock, allowList, protection preferences, and user-facing settings.

## Excluded data

Browsing history, URLs, image data, scores, caches, diagnostic data, model weights, internal IDs, unknown fields.

## Restore flow

1. Parse JSON.
2. Validate schema version.
3. Validate every setting.
4. Normalize domains, reject public-suffix allowlist entries, and enforce the 200-entry cap.
5. Preview changes.
6. Require explicit confirmation.
7. Save previous settings.
8. Apply new settings.
9. Refresh rules.
10. Restore previous settings if any step fails.

## Rollback

Previous valid settings are retained in memory during restore. If apply or rule refresh fails, the previous settings are written back and rules refreshed.