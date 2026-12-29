# PornGuard AI Web Application

Runnable Next.js App Router client. From the repository root run `npm install`, then `npm run dev --workspace @pornguard/web`.

## Current functional slices
- Responsive cat-branded Overview, Image scanner, Activity and Settings views.
- User-managed website host and keyword lists with validation.
- Preferences, lists and activity stored in IndexedDB.
- One-time migration of the first web slice's localStorage record into IndexedDB; the legacy key is removed only after a successful migration.
- Selected-image MIME/size validation (JPEG, PNG, WebP; maximum 20 MiB).
- A dedicated local Web Worker scanner boundary with explicit `unavailable` / `error` outcomes. It deliberately does not decode image pixels, load a model, or produce a verdict.
- Node tests for harmless synthetic image metadata fixtures.

## Privacy and boundaries
No image bytes, page content or scan data are uploaded. The worker receives the selected File object locally and returns `unavailable` until an independently approved local provider is implemented. No backend, accounts, analytics, telemetry, cloud scanning or remote moderation is included.

A normal website cannot inspect arbitrary tabs or block unrelated sites; that remains browser-extension functionality. This app does not bundle model weights. Model licensing, training-data provenance, contributor rights, privacy review and public distribution authorization remain separate open gates. A publisher's permission to redistribute a specific model artifact is not proof of training-data clearance or authorization for this web app.

## Validation
Run `npm test` at repository root for shared-core tests, web image-input tests, the web TypeScript check and production build. Use `npm run dev --workspace @pornguard/web` for local development. A build is not browser acceptance or a deployment.
