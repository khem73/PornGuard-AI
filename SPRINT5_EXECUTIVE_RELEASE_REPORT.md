# Sprint 5 Executive Release Report

Date: 2026-12-20
Branch: release/v040-public-launch-candidate
Starting HEAD: 95b0c9842cfb9b02ecbf7a4b4e023179f4d4ed43
Model SHA-256: c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f

## Summary

This release candidate keeps the existing AI engine and dev build. It does not publish a model-backed package. The model rights and provenance gate remains unresolved, so publishing bundled NudeNet weights is blocked. A model-free fallback is not a substitute for the AI product.

## What changed in this sprint

- Fixed `tools/fake_dom.mjs` so `document.contains()` reflects real attachment and removal instead of always returning true.
- Fixed `tools/verify_final_dev_build.py` so `buildZipSha256` is recorded and matches `zipSha256`.
- Re-ran the final dev build verification: 31/31 pass.
- Ran unit tests: content 136/136, activity 73/73, policy 127/127, social DOM 2/2.
- Completed evidence-backed model rights research.

## Hard blockers

1. Model weight redistribution rights unresolved (AGPL vs MIT conflict, Ultralytics derivative claim, no dataset provenance, adverse CSAM finding adjacent to NudeNet dataset).
2. 100-image Edge and Chrome E2E matrix not run in this sprint (still pending).
3. Multi-video and mixed-media E2E matrix not run in this sprint (still pending).
4. Chrome separate model-backed verification not run in this sprint.
5. Live social-platform support not established (level A synthetic only).

## Release status

- Model-backed public package: not published (blocked).
- Model-free fallback: available only as explicitly labelled alternative, not advertised as AI.
- Source branch pushed: pending final push.

## Next owner action

Obtain legal review of NudeNet weight redistribution and dataset provenance before any public model-backed release. Run the pending E2E matrices and Chrome verification, then update reports with real results.
