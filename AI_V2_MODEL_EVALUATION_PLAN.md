# AI V2 Independent Accuracy Evaluation Plan

Date: 20 December 2026
Status: **PLAN ONLY — NO EVALUATION RUN — NO WEIGHTS DOWNLOADED**

## Protocol

Metrics to record for each candidate on the same documented dataset:

- Precision (explicit)
- Recall (explicit)
- False-positive rate
- False-negative rate
- Threshold sensitivity (low/medium/high)
- Calibration (predicted vs. observed)
- Image-size robustness
- Video sampling coverage (frames sampled vs. events)
- Inference latency (p50, p95, p99)

## Candidates

| Candidate | Type | Status |
|---|---|---|
| NudeNet 320n | Detection | Private only; rights blocked |
| Owen XS | Classification | Research only; rights blocked |
| Others | — | Only when identity, contract and rights evidence established |

## Safeguards

- Use appropriately authorised, documented evaluation sources.
- Use an independent qualified evaluator.
- Do not collect, download or manually inspect sensitive material.
- Do not claim the model author's published accuracy is independently verified.
- Do not download additional weights or introduce dependencies without approval.

## Candidate comparison (current)

| Dimension | NudeNet | Owen XS |
|---|---|---|
| Model type | Detection | Classification |
| Regions | Yes | No |
| Weight licence | Unresolved | MIT declared (unverified) |
| Training-data rights | Unresolved | Unresolved |
| Browser integration | Existing | Experimental |
| Independent accuracy | Pending | Pending |
| Production status | Private only | Research only |

## Selection rule

Do not select a production model simply because its licence file looks more permissive. Selection requires: rights cleared, metadata verified, governed evaluation completed, Edge performance measured, policy mapping approved.