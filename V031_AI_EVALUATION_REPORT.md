# PornGuard AI V031 — AI Evaluation and Performance Report

Date: 19 December 2026

## Performance (measured)

From V031_FINAL_ENGINEERING_AUDIT section 7:
- Model: nudenet-320n.onnx, SHA-256 c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f
- Environment: Windows 11, Intel i5-12450H, 16 GB RAM, Edge 159 headless
- 3 fresh runs x 35 warm attempts: 105/105 valid, 0 failed
- Warm median: 118.9 ms; P95: 143.1 ms; max: 173.6 ms
- Model load avg: 409.7 ms; cold-to-ready wall avg: 445.3 ms
- Offscreen JS heap: ~5.2 MB
- Successful inference rate: 100% (reliability, not accuracy)

## Accuracy

STATUS: NOT MEASURED.

No labelled dataset was used. All fixtures are harmless synthetic images.
Precision, recall, false-positive rate, false-negative rate, per-class results,
and sample counts are NOT available.

No accuracy claims are made. Any future accuracy claim requires a licensed,
labelled evaluation set handled through an authorized independent evaluation
process with suitable safeguards.

## Conclusion

Performance: measured and documented. Accuracy: pending. No unsupported
accuracy claims are published.
EOF
echo done