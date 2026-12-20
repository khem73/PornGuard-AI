# Sprint 14 — Performance Report

Date: 20 December 2026

## Measured

- Browser smoke worker start time is recorded in `tools/browser_smoke_report.json`.
- Queue saturation test: 20 concurrent requests, queue holds 8, extra requests return `busy`.
- Provider pipeline: repeated requests reuse one provider instance.
- Missing model path returns an error instead of a safe verdict.

## Not measured

- Sustained long-session memory profiling.
- Real model inference latency.
- CPU and memory budgets for the experimental ONNX provider.

## Conclusion

The queue and unavailable-model behaviour passed. Detailed performance budgets for real inference remain NOT TESTED because no cleared model is bundled.