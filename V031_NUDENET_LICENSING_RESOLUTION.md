# PornGuard AI V031 — NudeNet Licensing Resolution or Exclusion Report

Date: 19 December 2026

## 1. Model identity and provenance

- File: models/nudenet-320n.onnx
- Size: 12,150,158 bytes
- SHA-256: c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f
- Source: notAI-tech/NudeNet v3.4-weights, file 320n.onnx; PyPI nudenet 3.4.2
- Embedded metadata: author Ultralytics, license AGPL-3.0, based on YOLOv8n
- Status: UNRESOLVED / BLOCKED / NOT CLEARED FOR PUBLIC REDISTRIBUTION

No written rights-holder clarification was obtained. No assumption of clearance is made.

## 2. Resolution attempt

Authoritative written licensing clarification for the actual model artifact was NOT obtained. Upstream clarification issues #198, #200, #204 remain open without maintainer resolution (checked to 19 Dec 2026).

## 3. Exclusion decision

Because the licence remains unresolved, the model is excluded from public distributables.

- Model-backed package (dist/pornguard-ai-v031-hardened.zip, SHA-256 1917d193c0e056e20fbcd089801994e7b054794dc6aece75d0a1a535eda44791) contains the model and is PERSONAL-TESTING ONLY. Not for public redistribution.
- Model-free package (dev/v031-hardened, 49 files) contains NO model weights and NO ONNX Runtime files. Verified by tools/package_content_test.py (PASS).

## 4. Model-free package verification

- No .onnx files present.
- No .wasm files present.
- No vendor/ort files present.
- Required notices present: LICENSE, THIRD_PARTY_NOTICES.md, third_party_licenses/.
- 50 files total.

## 5. Final eligibility

- Public release eligible artifact: model-free package only.
- Model-backed package: personal testing only, pending licence resolution.
EOF
echo done