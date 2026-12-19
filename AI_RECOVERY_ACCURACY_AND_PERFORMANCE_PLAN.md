# AI Recovery — Accuracy and Performance Plan

Date: 2026-12-19

## Benchmark plan

Metrics to measure (not yet measured):
- Precision, recall, false-positive rate, false-negative rate.
- Model init time, average/max inference latency.
- Memory usage, CPU usage, GPU usage.
- Queue failures, video-processing overhead, browser responsiveness.

## Method

- Numerical parity between Python and ONNX/browser outputs is separate from classification accuracy. Parity tests already exist (`tools/parity_test.py`).
- Accuracy requires a labelled benchmark dataset with appropriate rights.
- Use appropriately licensed, authorised, safely handled data.
- Do NOT ask the owner (a minor) to collect, inspect, annotate or handle explicit benchmark material. Sensitive evaluation must be handled by qualified adult testers using properly authorised data.

## Data handling

- No unlicensed or unauthorised training data.
- No collection of explicit material by the owner.
- Benchmark data must have clear rights and consent documentation.

## Status

Plan only. No benchmarks performed in this phase. No accuracy claims.