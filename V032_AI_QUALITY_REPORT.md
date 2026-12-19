# PornGuard AI V032 — AI Quality Report

Date: 19 December 2026

## Performance (measured, technical reliability only)

- Model: nudenet-320n.onnx, SHA-256 c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f
- Environment: Windows 11, Intel i5-12450H, 16 GB RAM, Edge 159 headless
- 3 fresh runs x 35 warm attempts: 105/105 valid, 0 failed
- Warm median: 118.9 ms; P95: 143.1 ms; max: 173.6 ms
- Model load avg: 409.7 ms; cold-to-ready wall avg: 445.3 ms
- Offscreen JS heap: ~5.2 MB
- Successful inference rate: 100% (reliability, not accuracy)

## AI pipeline review

- Model loading and initialization: reviewed; offscreen document handles load.
- Inference failure recovery: failed fetch returns `{ error: "fetch-failed" }`, counted as failed inference, never clean.
- Queue management: reviewed.
- Timeout handling: reviewed.
- Memory management: mediaMemory max 5000 entries, 30 days, flagged verdicts only.
- Duplicate processing: reviewed.
- Browser lifecycle recovery: reviewed; restart tests pass on Edge.
- Failure-safe behaviour: failures counted as failed, not clean.

## Accuracy

STATUS: NOT MEASURED.

No licensed, labelled evaluation dataset was available. All fixtures are harmless synthetic images. Precision, recall, false-positive rate, false-negative rate, per-class results, and sample counts are NOT available.

Dataset size: 0 labelled images.
Evaluation methodology: none performed.

## Conclusion

Performance measured and documented. Accuracy not measured. No accuracy claims published. The unresolved NudeNet model is not distributed publicly.
EOF
echo done