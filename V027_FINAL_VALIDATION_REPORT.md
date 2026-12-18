# V027 Final Validation Report

Date: 18 December 2026
Branch: `v027-real-provider-validation`
Commit under test: `4707321` (V027: validate real NudeNet runtime, timeout
recovery, and provider approval boundaries)

## Command

```
python tools/run_validation.py
```

Run from the `guardian/` project root. Tool paths used by the runner:

- bun: `C:\Users\atnkh\AppData\Local\Programs\@codebufffreebuff-desktop\resources\bun\bun.EXE` (bun 1.4.2)
- python: `C:\Users\atnkh\AppData\Local\Programs\Python\Python312\python.EXE`
- edge: not on PATH; browser tests locate Microsoft Edge internally

Result: exit code 0, `All required checks passed`.

## Checks run (36 total, all exit 0)

| # | Check | Exit |
| --- | --- | --- |
| 1 | Bun unit tests (`bun test`) | 0 |
| 2 | Bun tools/v020_backup_restore.mjs | 0 |
| 3 | Bun tools/v020_diagnostic_privacy.mjs | 0 |
| 4 | Bun tools/domains_keywords_test.mjs | 0 |
| 5 | Bun tools/rules_test.mjs | 0 |
| 6 | Bun tools/v022_mock_provider_test.mjs | 0 |
| 7 | Bun tools/v024_golden_parity_test.mjs | 0 |
| 8 | Bun tools/v024_evidence_test.mjs | 0 |
| 9 | Bun tools/v025_evidence_schema_test.mjs | 0 |
| 10 | Bun tools/v025_golden_parity_test.mjs | 0 |
| 11 | Bun tools/v025_provider_conformance_test.mjs | 0 |
| 12 | Bun tools/v025_multi_model_adapter_test.mjs | 0 |
| 13 | Bun tools/v025_pipeline_test.mjs | 0 |
| 14 | Bun tools/v025_cache_test.mjs | 0 |
| 15 | Bun tools/v025_security_test.mjs | 0 |
| 16 | Bun tools/v026_provider_factory_test.mjs | 0 |
| 17 | Bun tools/v026_provider_conformance_test.mjs | 0 |
| 18 | Bun tools/v026_adapter_gate_test.mjs | 0 |
| 19 | Bun tools/v026_cache_provider_change_test.mjs | 0 |
| 20 | Bun tools/v026_provider_lifecycle_test.mjs | 0 |
| 21 | Bun tools/v026_security_test.mjs | 0 |
| 22 | Bun tools/v027_timeout_recovery_test.mjs | 0 |
| 23 | Bun tools/v027_privacy_test.mjs | 0 |
| 24 | Python research tests (tools/model_research/tests.py) | 0 |
| 25 | Model-free build tests (tools/model_free_build_test.py) | 0 |
| 26 | Build required files tests (tools/build_required_files_test.py) | 0 |
| 27 | V026 build boundary tests (tools/v026_build_boundary_test.py) | 0 |
| 28 | Browser tools/browser_status_test.py | 0 |
| 29 | Browser tools/browser_content_test.py | 0 |
| 30 | Browser tools/browser_lifecycle_test.py | 0 |
| 31 | Browser tools/browser_smoke.py | 0 |
| 32 | Browser tools/browser_model_free_test.py | 0 |
| 33 | Browser tools/browser_provider_pipeline_test.py | 0 |
| 34 | Browser tools/browser_timeout_recovery_test.py | 0 |
| 35 | Browser tools/browser_real_nudenet_pipeline_test.py | 0 |
| 36 | Summary | 0 (All required checks passed) |

## Key test counts

- Bun unit tests: 133 passed, 0 failed.
- Bun V027 timeout/recovery: 42 passed, 0 failed.
- Bun V027 privacy: 27 passed, 0 failed.
- Python research tests: 22 passed, 0 failed.
- Model-free build tests: 140 passed, 0 failed.
- Build required files tests: 83 passed, 0 failed.
- V026 build boundary tests: 35 passed, 0 failed.
- Browser status test: 18 passed, 0 failed.
- Browser real NudeNet pipeline test: 30 passed, 0 failed (Edge 159, headless,
  temporary profile, harmless synthetic fixtures only).
- Browser timeout/recovery test: 14 passed, 0 failed.
- V026 conformance suite: 281 passed, 0 failed, 110 requests; gate 6/6.

## Frozen v0.14.1 verification

- Tag `v0.14.1`: `cfe914774cfd17101e5109cf197cbb86f7da92d6` (unchanged).
- Frozen model SHA-256 (`extension/models/nudenet-320n.onnx`):
  `c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f` (matches).
- Frozen ZIP SHA-256 (`dist/pornguard-ai-0.14.1.zip`):
  `e259b0e5b26b832b42d34b7b2c8da024bf2914b54f9520ab1dc228c3dc04ed0d` (matches).

## Working tree

- Branch: `v027-real-provider-validation`
- HEAD: `4707321`
- `git status`: clean (nothing to commit, working tree clean) before this
  report was added.

## Notes

- No remote push was performed. No public ZIP was built.
- No model weights were downloaded, trained, fine-tuned, redistributed, or
  published. Harmless synthetic fixtures only.
- Production thresholds and model-specific score interpretation were not
  changed. Frozen v0.14.1 was not modified.
