# AI accuracy evidence reconciliation — 27 December 2026

## Decision

**Limited benign-regression result: PASS. Overall AI detection accuracy: NOT ESTABLISHED.**

The historical evidence is real and now reconciled against the candidate's pinned NotSoSafety Nano v0.10-preview model. It supports a narrow statement about false-positive behaviour on a synthetic, ordinary-content corpus. It does not support a general accuracy percentage or a claim that explicit-content detection is accurate.

## Exact model and corpus

- Model: NotSoSafety Vision Nano v0.10-preview.
- Model SHA-256: `286184983a33cbb99c53ca920f6a1d08d28bda6ede994fcd7ce5827993912675`.
- Historical qualification record: `tools/qualification/qualification_result.json`, created `2026-12-21T17:05:00Z`, source commit `94cd1919de4befc07544f425fe20cd240280bc00`.
- Corpus manifest SHA-256 recorded by that qualification run: `208ea9daf6c7c17a6fae2f9fa5933b7c40ea15cd41ee9ed78c3c53bc26bdbbb3`.
- Corpus size: 360 fixtures; 160 base fixtures and 200 generated variants; 20 ordinary-content categories.
- Provenance: 360 synthetic-generated fixtures.
- Expected outcomes: 360 ordinary; **zero positive-class examples**.
- Stored inference results: 360/360 passed preprocessing, inference and output validation; all records carry the same pinned model hash; manifest IDs and image hashes reconcile with the result records.

## Recomputed benign false-positive result

The stored model scores were re-evaluated against the checked-in production policy in `extension/notsosafety_policy.js`: photo cutoff 0.5, the exact low/medium/high profile thresholds, and the suggestive threshold. Any non-safe output on this all-ordinary corpus was counted as a false positive.

| Sensitivity | Flagged ordinary fixtures | Observed synthetic FPR |
|---|---:|---:|
| Low | 0/360 | 0.00% |
| Medium | 0/360 | 0.00% |
| High | 0/360 | 0.00% |

For 0/360, the two-sided 95% Wilson upper bound is approximately 1.06%. This interval applies only to this generated fixture set; it is not a bound on real-world false-positive performance.

## Historical regression evidence kept separate

- `V015_EVAL_REPORT.md` records a separate 120-fixture benign-only study on the earlier NudeNet v0.14.1 model. Its point-estimate FPRs were low 1.67%, medium 4.17%, high 5.00%; it explicitly records precision, recall, true positives, false negatives and FNR as not measured. It is useful historical regression evidence, but it is **not** the NotSoSafety candidate's model evaluation.
- `SPRINT15_FALSE_POSITIVE_REPORT.md` records 21 passing policy regression checks (including fashion, gym, swimwear and ordinary affection). These are regression checks, not a representative labelled detection benchmark.
- The current candidate's exact-package browser tests (run #178, 31/31 Chrome and 31/31 Edge) establish integration/runtime behaviour, not classification accuracy.

## Why the overall flag remains false

The corpus has no positive-class samples. Therefore it cannot measure true positives, false negatives, explicit-content recall, precision, F1, or the false-negative rate. Synthetic-generated examples also cannot establish real-world generalisation. The 360/360 valid inference result is a model/runtime correctness result; it is not a 100% accuracy result.

**Gate disposition:** close the benign synthetic false-positive regression sub-check as PASS and retain `ai_accuracy_established=false` for the broader production-quality claim. Do not turn the overall flag on based on a negative-only synthetic corpus.

## Reproduction references

- [Corpus manifest](https://github.com/khem73/PornGuard-AI/blob/0d32a4951969bb261f0c374228b07ca37dc8ef39/tools/qualification/corpus/manifest.json)
- [Stored model outputs](https://github.com/khem73/PornGuard-AI/blob/0d32a4951969bb261f0c374228b07ca37dc8ef39/tools/qualification/corpus/results.json)
- [Qualification record](https://github.com/khem73/PornGuard-AI/blob/0d32a4951969bb261f0c374228b07ca37dc8ef39/tools/qualification/qualification_result.json)
- [Policy implementation](https://github.com/khem73/PornGuard-AI/blob/0d32a4951969bb261f0c374228b07ca37dc8ef39/extension/notsosafety_policy.js)
- [Current candidate browser acceptance](https://github.com/khem73/PornGuard-AI/actions/runs/52066490098)

No synthetic record was relabelled, no model threshold was changed, and no new sensitive dataset was introduced.
