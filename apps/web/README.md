# PornGuard AI Web Application

Runnable Next.js App Router client. From the repository root run `npm install`, then `npm run dev --workspace @pornguard/web`.

## First functional slice
- Responsive cat-branded Overview, Image scanner, Activity and Settings views.
- User-managed website host and keyword lists with validation.
- Preferences, lists and activity stored in this browser's localStorage.
- Selected-image MIME/size checks (JPEG, PNG, WebP; maximum 20 MiB).
- Explicit unavailable state: no AI inference is claimed until a separately approved local model adapter is implemented.

## Privacy and boundaries
No image bytes or scan records are uploaded. The app uses system fonts and does not load third-party analytics or font services. A normal website cannot inspect arbitrary tabs or block unrelated sites; that remains the browser extension's responsibility. This app does not bundle model weights. Model distribution, training-data provenance, contributor rights, privacy review and public distribution authorization remain separate open gates.

## Validation
Run `npm test` at repository root for shared tests, web type-check and production build. Use `npm run dev --workspace @pornguard/web` for local development. A build is not browser acceptance or a deployment.
