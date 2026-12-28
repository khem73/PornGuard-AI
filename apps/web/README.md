# PornGuard AI Web Application

Planned client: Next.js + React + TypeScript. This directory is an architecture boundary at the foundation stage; it is not yet a runnable Next.js app.

## V1 boundary

- Public product page, local dashboard, user-selected image scanner, settings and local activity view.
- User-managed host and keyword rules stored locally.
- Responsive, accessible UI using the existing cat-out product identity.
- AI inference, once separately approved, runs in a Web Worker through an ONNX Runtime Web adapter.

## Explicit non-goals

- A normal web page cannot inspect arbitrary tabs or block websites outside itself. That remains an extension responsibility.
- No image uploads, cloud moderation, analytics, telemetry, server-side scan history, accounts or cloud sync by default.

## Integration rules

1. Consume `@pornguard/protection-core` for request/result, host-rule and preference validation.
2. Accept user-selected local files only; validate MIME type and size before inference.
3. Keep model/provider details behind a Web Worker adapter.
4. Display `unavailable`, `error`, `uncertain`, `flagged` and `safe` as distinct states. Never display failed inference as safe.
5. Do not bundle model weights until exact-artifact rights, training-data provenance and distribution approval are resolved.

## Status

No framework scaffold, lockfile, deployment or hosting is included yet. Those are the next web-app milestone after the shared contracts are reviewed.
