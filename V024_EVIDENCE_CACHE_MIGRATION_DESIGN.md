# PornGuard AI V024 — Evidence Cache Migration Design

Date: 17 December 2026
Status: DESIGN.

## Versioned record schema

```
{ provider, model, model_sha256, schema_version, policy_version, verdict, score, explicit_score, suggestive_score, timestamp }
```

## Migration rules

- Old NudeNet records (no provider/model/schema_version) are ignored and rescanned.
- Unknown provider/model/schema version -> ignore + rescan.
- Corrupt record -> ignore.
- Expired result -> rescan.
- Invalid verdict -> reject (never safe).
- No cross-model score interpretation.

## Tests

Old-format, new-format, unknown provider, unknown model version, unsupported schema, corrupt, expired, invalid verdict — to be covered by future cache tests. Not yet implemented; documented as design.
