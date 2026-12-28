# PornGuard AI app foundation architecture

**Status:** first shared-contract implementation; web and Android directories are architecture boundaries only.
**Work branch:** `work/app-foundation-20261229`.
**Base commit:** `61a38a2bf34661ecc3bc1faa7fd026ffb545e186`.

## Product surfaces

| Surface | Responsibility | V1 protection boundary |
| --- | --- | --- |
| Web app | Product site, local dashboard, user-selected image scanner, settings | Only media selected inside the web app; cannot inspect arbitrary tabs. |
| Android app | Native dashboard, settings, local scanner, activity | Only media explicitly selected inside the app; no device-wide interception. |
| Browser extensions | Browser page and navigation controls | Browser APIs and permissions remain platform-specific. |

## Dependency direction

`apps/web` and `apps/android` depend on the platform-neutral contract. Browser extension clients may adopt it later through an adapter. Shared code must not import DOM APIs, `chrome.*`, `browser.*`, Android framework classes, filesystem globals or network clients.

```text
apps/web ───────┐
                ├── packages/protection-core
apps/android ───┤
                └── extension adapters (future integration)
```

## Scan state contract

- `completed`: includes provider identity, model version, and one explicit verdict: `safe`, `flagged` or `uncertain`.
- `unavailable`: inference did not run; contains a reason code and no verdict.
- `error`: inference failed; contains a reason code and no verdict.

An unavailable/error result must never be represented as `safe`. An uncertain result is not a safe result.

## Input and privacy boundaries

- Scanner input is bounded `Uint8Array` data passed by a platform adapter, never a remote URL.
- Accepted initial image types: JPEG, PNG and WebP. Maximum payload: 20 MiB.
- Web and Android V1 accept user-selected images; extension adapters may pass browser media only under their own explicit consent and permissions.
- Default preferences are local-only; the validator rejects disabling the local-only invariant.
- This foundation introduces no backend, telemetry, analytics, image upload, remote moderation or account sync.

## User-managed host rules

The shared normalizer accepts only an HTTP(S) root URL or bare hostname and returns a canonical lowercase hostname. It rejects credentials, paths, query strings, malformed labels, localhost and non-HTTP protocols. Rule storage and enforcement are platform-specific.

## Model and release gate

The repository default branch at the base commit contains older extension material and legacy detector references. This work deliberately does not copy those model files or activate model inference. The separately discussed 0.16.0 AI candidate recorded `training_data_cleared: false` and `public_distribution_authorized: false`. Reuse in a distributable app requires exact-artifact verification, training-data/rights review, third-party notices, contributor review, privacy/security review and explicit distribution authorization.

## Implementation sequence

1. Foundation: workspace root, shared contracts, unit tests and app boundaries (this change).
2. Web shell: runnable Next.js app, design system, landing page, dashboard and settings.
3. Web scanner: local file flow, Web Worker adapter and explicit failure states.
4. Android shell: Gradle project, Compose navigation, theme, local preferences and system media picker.
5. Android scanner: Android-specific ONNX adapter after the model-rights gate.
6. Integration: versioned settings import/export, optional pairing design and cross-platform regression matrix.

## Verification boundaries

Shared-contract unit tests are not browser/device tests, model-accuracy evidence, security/privacy-law review or store approval. Each app requires its own build, runtime and platform acceptance evidence.
