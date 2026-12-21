# AI Metrics and Limitations

**Project:** PornGuard AI
**Sprint:** 32
**Branch:** fix/sprint29-final-ai-release-candidate
**Report date:** 2026-12-21

## 1. Metrics established

| Metric | Value | Source |
|---|---|---|
| Model init time (Edge) | 97.3 ms (cold, includes load+decode+resize+inference) | browser_smoke_edge_report.json |
| Model init time (Chrome) | 179.6 ms (cold) | browser_smoke_chrome_report.json |
| Warm inference median (Edge) | 100.25 ms | browser_smoke_edge_report.json |
| Warm inference median (Chrome) | 198.55 ms | browser_smoke_chrome_report.json |
| Warm inference max (Edge) | 107.7 ms | browser_smoke_edge_report.json |
| Warm inference max (Chrome) | 216.9 ms | browser_smoke_chrome_report.json |
| AI init time (Edge, acceptance) | 359 ms | browser_ai_acceptance_report.json |
| Inference avg (Edge, acceptance) | 182 ms | browser_ai_acceptance_report.json |
| Inference max (Edge, acceptance) | 285 ms | browser_ai_acceptance_report.json |
| Timeouts (all tests) | 0 | All reports |
| Queue failures (all tests) | 0 | All reports |
| AI acceptance pass rate | 100/100 | browser_ai_acceptance_report.json |
| Chrome smoke pass rate | 17/17 | browser_smoke_chrome_report.json |
| Edge smoke pass rate | 17/17 | browser_smoke_edge_report.json |
| Model-free regression | 20/20 | Console output |
| Labels | 4 | notsosafety_manifest.js |
| Sensitivity profiles | 3 (gate, block, strict) | notsosafety_policy.js |

## 2. Metrics NOT established

| Metric | Status | Reason |
|---|---|---|
| True positives | NOT ESTABLISHED | No labelled evaluation set |
| False positives | NOT ESTABLISHED | No labelled evaluation set |
| True negatives | NOT ESTABLISHED | No labelled evaluation set |
| False negatives | NOT ESTABLISHED | No labelled evaluation set |
| Precision | NOT ESTABLISHED | No ground truth |
| Recall | NOT ESTABLISHED | No ground truth |
| F1 score | NOT ESTABLISHED | No ground truth |
| Confusion matrix | NOT ESTABLISHED | No ground truth |
| Confidence distribution (real data) | NOT ESTABLISHED | No real-world inference data collected |
| Per-class accuracy | NOT ESTABLISHED | No labelled data |
| Detection accuracy percentage | NOT ESTABLISHED | No ground truth |
| Threshold optimality | Not independently verified | Thresholds from provider metadata |
| P95/P99 latency | Not computed | Only 10 samples per browser |
| Memory consumption | Not measured | No profiler invoked |
| CPU utilization | Not measured | No profiler invoked |

## 3. Why accuracy cannot be established

- No labelled evaluation dataset exists in the repository.
- No authorized ground-truth labels are available.
- Synthetic fixtures (gradient images, solid colors) cannot serve as representative adult-content samples.
- The model is a third-party model (NotSoSafety v0.10-preview); its training data and evaluation are outside this project's control.
- Fabricating labels or presenting synthetic results as real-world accuracy would be misleading.

## 4. What synthetic testing can and cannot show

- Can show: software correctness (loading, preprocessing, inference, postprocessing, fail-closed behavior, consistency).
- Cannot show: real-world detection accuracy, precision, recall, or threshold optimality on actual content.

## 5. Limitations

- All metrics are from a single machine (Windows, x86-64) with specific browser versions.
- No cross-hardware or cross-machine comparison.
- No longitudinal (repeated runs over time) data.
- Model provenance is third-party; independent rights clearance is not established.