# PHASE 3B.2A EDGE ACCEPTANCE REPORT

## Environment
- Browser: Microsoft Edge 159.0.4402.78
- Candidate ZIP: `dist/pornguard-ai-0.14.2-model-backed.zip`
- ZIP SHA-256: `0cde42eaa815ae0cef78dce45788e896759c7ca310dd1c22bd5808db39ca94fb`
- Profile: clean disposable profile

## Results
- First-run onboarding: consent granted through real checkbox and acceptance button (image/video tests).
- Inactive protection before consent: verified (no scan, no observers, no workload writes).
- Model initialization: success, provider wasm.
- Image classification: 9/9 passed (`tools/image_inference_edge_report.json`).
- Video classification: 13/13 passed (`tools/video_inference_edge_report.json`).
- Diagnostics and network privacy: 67/67 passed (`tools/diagnostics_edge_report.json`).
- DNR ruleset: active redirect mode, no rule error.
- Warmup: engine ready after consent.
- Decline/revocation: consent-integrity and lifecycle tests cover revocation; scanning stops after revocation.
- Restart/consent persistence: consent state persisted in onboarding storage; re-acceptance restores protection.
- No browser console errors during diagnostics.

## Evidence files
- `tools/image_inference_edge_report.json`
- `tools/video_inference_edge_report.json`
- `tools/diagnostics_edge_report.json`

## Outcome
Edge exact-package acceptance: PASS.