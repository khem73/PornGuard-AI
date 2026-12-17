# Model Research Harness (Research Only — NOT Shipped)

This folder is the isolated research environment for the v0.15 alternative
model investigation. It is **not** part of the extension and is never copied
into `dist/pornguard-ai-*.zip`. Production files (`extension/`, `dist/`,
`manifest.json`, model, thresholds) are not modified.

Status words: **VERIFIED**, **PARTIALLY VERIFIED**, **FAILED**, **NOT TESTED**,
**NOT MEASURED**, **PROPOSED**. This is engineering research, not legal advice.

## Files

| Path | Purpose |
| --- | --- |
| `catalog.json` | Pinned licence and provenance manifest for the two primary candidates and the frozen baseline. |
| `models.py` | Verified input/output contracts, input validation, deterministic Python preprocessing copy, output normalisation/softmax, opset reader, ONNX metadata inspection, run statistics. |
| `inspect_models.py` | Checks candidate hashes and sizes, loads each ONNX file with ONNX Runtime CPU, runs deterministic probes and writes `metadata_report.json`. |
| `fetch_models.py` | The only research file that uses the network. Explicitly downloads the pinned ONNX files into a folder outside the repository and verifies size/SHA-256. |
| `edge_harness/` | Standalone Edge research extension (`PornGuard Model Research Probe (NOT PRODUCTION)`), manifest, service worker and `probe.js` inference adapters. |
| `edge_feasibility.py` | Builds a temporary copy of the research extension, copies ONNX Runtime Web and candidate weights into it, runs headless Edge, measures load/latency/memory/CPU/stability and benign-fixture false positives, and writes `edge_feasibility_report.json`. |
| `tests.py` | Automated checks for metadata, input/output validation, invalid values, loading errors, deterministic helpers, no-network behaviour, report redaction and isolation. |
| `metadata_report.json` | Aggregate ONNX metadata report for baseline and both candidates (no local paths). |
| `edge_feasibility_report.json` | Aggregate Edge results (latency, memory, CPU, stability, benign fixture counts). |
| `owen_scoring.py` / `qual_harness/owen_scoring.js` | Research-only Owen XS model-specific adapter: output validation and normalised score conversion. No thresholds. |
| `owen_policy_mapping.py` | Research-only policy-evidence mapping: preserves NSFL/NSFW/SFW, model prediction, score margin and near-tie diagnostic, invalid result as UNKNOWN/ERROR. No thresholds or production verdict. |
| `V015_OWEN_LICENSE_RESOLUTION.md`, `V015_OWEN_POLICY_MAPPING_PROPOSAL.md`, `V015_OWEN_FINAL_PERFORMANCE_REPORT.md` | Final research-only licensing, policy mapping and performance reports. The license report includes the rights-holder and legal-review question list. |
| `V015_NEXT_PHASE_MODEL_SELECTION_PLAN.md` | Proposed plan to resolve licensing and choose the final model. No downloads, external requests, purchases or integration. |
| `V015_NEXT_PHASE_DECISION_MATRIX.md` | Final-for-review matrix of the three model paths on eight criteria, outstanding licensing questions, technical risks and recommendations. |
| `V015_LICENSING_REQUEST_REVIEW_PACKET.md` | Draft request packet and review forms for parent/guardian and qualified legal reviewer; NOT SENT. |
| `V015_OWEN_LEARNING_GUIDE.md` | Beginner guide with worked adapter, schema versioning, evidence mapping and policy separation examples. |
| `validate_owen_outputs.py` / `owen_output_validation_report.json` | Inspect the pinned Owen ONNX contract, graph operators and deterministic probes; aggregate report. |
| `qual_harness/` | Isolated qualification probe (`PornGuard Owen Qualification Probe (NOT PRODUCTION)`, no permissions) with `owen_scoring.js`, `qual_probe.js`, `baseline_adapter.js`. |
| `qual_common.py` | Shared temp-extension builder, Edge launch, probe control, process-tree memory/private/peak snapshots, CDP heap and stats. |
| `owen_memory_profile.py` / `owen_memory_profile_report.json` | Stage-by-stage Edge memory profile, incremental deltas, repeated-inference growth and session release check. |
| `owen_benchmark.py` / `owen_benchmark_report.json` | 5 alternating repetitions comparing frozen v0.14.1 and Owen XS with one script and protocol. |
| `make_owen_fixtures.py`, `owen_stability.py` / `owen_stability_report.json` | 48 additional harmless synthetic fixtures, 168-fixture stability test (3 runs each) and 100-scan repeated inference. |
| `owen_scoring_test.mjs` | Deterministic JavaScript checks for the Owen scoring adapter (run with Bun). |
| `owen_tests.py` | Automated checks for the Owen adapter, malformed results, fixtures, aggregate reports, no-network rules, isolation, licensing documents and frozen release. |

## Data and licence rules

1. **Harmless synthetic fixtures only.** The runner reuses
   `tools/eval/make_synthetic.py` (seed 20261216) and deletes the temporary
   fixture folder after the run. No explicit material is used.
2. **Weights stay outside Git.** Downloaded ONNX files live in a folder outside
   `guardian/` (default: `%TEMP%/pg_model_research_weights`). The local
   `.gitignore` also blocks model binaries.
3. **No network during inference.** Edge runs with all DNS names mapped to
   `127.0.0.1` and background networking disabled. The research probe fetches
   only a `chrome-extension://` URL for its own local model file.
4. **Aggregate-only reports.** Reports hold counts, timings and hashes, not file
   names, paths, image data or per-item rows. `tools/eval/report.py` enforces
   this.
5. **Precision, recall, TP, FN and FNR are NOT MEASURED.** Harmless fixtures
   have no positive class. No approved classifier threshold exists; the
   threshold table in the report is illustrative only.

## Run

From `guardian/`:

```bash
# 1. Optional: download pinned candidate weights outside the repository.
python tools/model_research/fetch_models.py --dest "C:/Users/<you>/AppData/Local/Temp/pg_model_research_weights"

# 2. Inspect ONNX metadata (requires weights).
python tools/model_research/inspect_models.py --weights-dir "C:/Users/<you>/AppData/Local/Temp/pg_model_research_weights"

# 3. Run the Edge feasibility and performance measurements.
#    Takes about 5-8 minutes; run in the background and read the log.
python tools/model_research/edge_feasibility.py --weights-dir "C:/Users/<you>/AppData/Local/Temp/pg_model_research_weights" --runs 3 --scans 100

# 4. Automated tests (no candidate weights needed).
python tools/model_research/tests.py

# 5. Owen XS qualification phase (research only; run Edge scripts one at a time).
python tools/model_research/validate_owen_outputs.py --weights-dir "<temp-weights>"
python tools/model_research/owen_memory_profile.py --weights-dir "<temp-weights>"
python tools/model_research/owen_benchmark.py --weights-dir "<temp-weights>"
python tools/model_research/owen_stability.py --weights-dir "<temp-weights>"
bun tools/model_research/owen_scoring_test.mjs
python tools/model_research/owen_tests.py
```

Quick smoke test without fixtures:

```bash
python tools/model_research/edge_feasibility.py --runs 1 --scans 5 --skip-fixtures
```

## What the tests prove and do not prove

The tests prove that the model contracts are documented correctly, invalid
inputs and outputs are rejected, model-loading errors are handled, the helpers
are deterministic, inference needs no network, reports are aggregate-only and
the production release is untouched. They **do not** prove real-world accuracy,
recall, product safety or legal clearance.
