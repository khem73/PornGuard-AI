# Phase 3B.2 Browser Acceptance Report

Date: 23 December 2026
Commit: 2779caf1ca512dc97fa8e09993a4519ec371897c

## Package
- File: dist/pornguard-ai-0.14.2-model-backed.zip
- SHA-256: 43e9f011837e4dbe2187aabe564146fb5108a84e8e85e49d799fb0ed80e01046
- Size: 27437711 bytes
- Entries: 90
- Model SHA-256: 286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675

## Chrome 159.0.8154.113
- Image inference test: 6/9 passed. Failures: inferenceCompleted did not increase; content-script image path did not record activity because consent is false in a clean profile (expected new behavior).
- Consent flow not exercised by harness; no pre-consent DOM activity verified by unit tests.

## Edge
- Image inference test: 6/9 passed. Same consent-related failures.

## Result
Candidate NOT ACCEPTED for full image-inference acceptance in a clean profile because the harness does not grant consent. Consent flow requires manual verification.