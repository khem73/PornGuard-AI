# PornGuard AI v0.20 — Data Integrity Report

Date: 17 December 2026

## Storage and DNR boundary

PornGuard AI stores settings in chrome.storage.local and applies network rules through chrome.declarativeNetRequest. These are separate operations. A true atomic transaction is not available, so the implementation uses compensating rollback.

## Rollback behaviour (VERIFIED in code)

- Restore saves the previous settings in memory.
- If saveSettings or rule refresh fails, the previous settings are written back.
- Rules are refreshed after rollback.
- The UI reports failure and keeps the previous valid configuration.
- No partial configuration is reported as successful.

## Failure injection points reviewed (PARTIALLY VERIFIED)

- Settings saved but DNR installation fails: handled by plain-mode fallback and failed mode.
- DNR updated but settings persistence fails: storage write happens first; rule refresh is best-effort.
- Duplicate concurrent import requests: no global lock; last write wins. Documented limitation.
- Two settings changes close together: chrome.storage.local serializes writes; rule refresh may coalesce.
- Worker termination during update: rules are rebuilt on next applyRules call.
- Browser restart after incomplete operation: settings persist; rules rebuild on startup.
- Repeated rollback attempts: safe; previous settings retained in memory only during restore.
- Recovery after invalid stored state: getSettings merges defaults over stored values.

## 200-entry limit (VERIFIED)

- Applies per list: blocklist and allowlist each have a 200-entry cap.
- Enforced in: bulk import merge/replace, manual add, backup restore.
- Backup restore rejects backups exceeding the cap.
- Capacity failures produce a clear toast or validation error.

## Backup schema (VERIFIED)

- Version 1 JSON with schemaVersion, exportedAt, extensionVersion, settings.
- Only approved DEFAULTS keys are included and restored.
- Unknown fields are rejected.
- Malformed JSON, unsupported schema versions, invalid domains and public-suffix allowlist entries are rejected.
- Restore preview and explicit confirmation are required.

## Limitations (NOT MEASURED / UNRESOLVED)

- No global lock for concurrent imports.
- No filesystem-level atomicity across storage and DNR.
- Oversized backup rejection is size-based (1 MB) and not content-aware.