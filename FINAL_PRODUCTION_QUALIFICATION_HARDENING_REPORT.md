# Final Production Qualification Hardening Report

Date: 21 December 2026

Integration branch: `production/final-qualification-hardening`

Starting SHA: `af3ff5c4ee08f4a9a384303e5520c0caa75be54a`

## Packages

- Model-free: `dist/pornguard-ai-0.14.1-public-beta.zip`
  - SHA-256: `cf6056675fbe6489047810b98f3beb2ad03f2f1f305aff111a6bbf13e7f6e906`
- Model-backed: `dist/pornguard-ai-0.14.1-model-backed.zip`
  - SHA-256: `d93fbee489cf5beed9f8b1c7004c5a701932a27acbc5065780cf717f6212ab65`

## Browser acceptance

- Model-backed Edge: 13/13
- Model-backed Chrome: 13/13
- Model-free Edge: 13/13
- Model-free Chrome: 13/13

## Security

- pip-audit: no known vulnerabilities.
- Semgrep: 3 low findings in `extension/demo.js`.
- Bandit: 10 findings in `build.py`, 1 medium build-time download.
- SBOMs: both pass CycloneDX 1.5 schema validation.
- `nudenet>=3.4` removed from `requirements.txt`.
- Gitleaks not installed; manual secret scan found no secrets.
- OSV-Scanner not installed; pip-audit provides OSV-backed Python dependency coverage.

## Model provenance

- Pinned revision `2b91a4a71e722fd2029d9a6d06f63022a8750fe5` exists on Hugging Face and is labeled `v0.10-preview`.
- Model SHA-256 and size match pinned metadata.

## Privacy and permissions

- `host_permissions: <all_urls>` is required for content scanning and DNR.
- Content script runs in all frames.
- Runtime network calls are limited to local extension resources, optional blocklist refresh, and model loading in the demo.
- `store/privacy.html` remains marked draft.

## Final decisions

- Technical qualification: GO
- Security qualification: GO
- Legal/public distribution: PENDING QUALIFIED REVIEW

Legal flags remain unchanged and false.
No public distribution was authorized.
