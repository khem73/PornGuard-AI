# Repository-wide app development guardrails

- Work on non-release branches; never merge, publish, deploy, tag or submit to an app store without the required explicit release approval.
- Do not change `training_data_cleared` or `public_distribution_authorized` flags. The existing AI model rights/training-data review remains unresolved.
- Do not copy legacy model files from the current default branch into new web/Android app builds.
- No image upload, remote moderation, analytics, telemetry, or account sync by default. Keep image bytes and scan results local.
- Only process media explicitly selected by the user in the web/Android application.
- Distinguish completed `safe`, `flagged`, and `uncertain` results from `unavailable` and `error`. Never translate failure into safe.
- Do not claim universal content or device-wide protection.
- Use harmless synthetic/benign fixtures in tests; do not add explicit content to tests, fixtures, screenshots or documentation.
- Keep platform-specific APIs behind adapters. Shared code must remain platform-neutral.
- Report tests actually run. Do not claim browser/device runtime testing unless executed on those platforms.
