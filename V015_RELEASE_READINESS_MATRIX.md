# PornGuard AI v0.15.0 Model-Free Public Beta — release readiness matrix

Date: 26 December 2026

| Area | Status | Evidence | Remaining condition |
|---|---|---|---|
| Public-profile build | PASS | CI run #76 built the exact PR candidate ZIP with 47 files. | None for the tested source commit. |
| Model/runtime exclusion | PASS | Package inspection 39/39; no model weights, ONNX Runtime, WASM runtime or offscreen permission. | Do not market this package as AI image/video detection. |
| ZIP integrity and manifest | PASS | ZIP inspection 39/39, manifest and member hashes match, CRC checks pass. | Rebuild and revalidate any changed package. |
| Negative artifact tests | PASS | 16/16 invalid-package cases rejected. | None for tested cases. |
| Model-free background behavior | PASS | 33/33 tests. | Interactive browser testing remains separate. |
| Signed-update behavior | PASS | 24/24 tests; remote updates remain disabled in this candidate. | Do not claim remote updates are active. |
| Required-file validation | PASS | Public-profile required-file tests 83/83. | None for tested profile. |
| Model-free development-copy tests | PASS | 56/56 tests. | Not a substitute for browser acceptance of the exact ZIP. |
| Exact ZIP checksum | PASS | SHA-256 92f5d7ae98fd916c37d44e4ec2745f3d4792dd7be9070d7e381ee9ebb8e94972. | Any package change requires a new checksum. |
| Chrome exact-ZIP acceptance | NOT RUN | No current CI result for interactive stable Chrome acceptance of this exact ZIP. | Run and preserve exact-SHA test evidence. |
| Edge exact-ZIP acceptance | NOT RUN | No current CI result for interactive stable Edge acceptance of this exact ZIP. | Run and preserve exact-SHA test evidence. |
| AI image/video accuracy | NOT APPLICABLE TO THIS PACKAGE | No AI model or media inference is included. | A future AI-enabled package needs separate representative accuracy evaluation. |
| Privacy documentation | PARTIALLY READY | Privacy policy and store drafts now describe URL processing, optional title/visible-text keyword rules, local storage, unavailable media classification and normal browser requests. | Host final policy and complete independent/privacy/store review. |
| Operator identity and contact | OPEN | Verified operator name, postal address and dedicated privacy-request contact are not in the publication record. | Eligible release operator must supply accurate details. |
| Store declarations | OPEN | Draft permission and data-use materials exist. | Eligible release operator must personally complete the live Partner Center declarations. |
| Contributor/source provenance | PARTIAL | Historical Freebuff attribution and commit history are retained. | Review applicable contributor permissions and third-party source conditions for the exact distribution scope. |
| Training-data rights | NOT INCLUDED IN THIS ZIP | The model-free package contains no model weights or training data. | Keep rights review open for any future AI-enabled package; await the relevant rights-holder response. |
| Public distribution authorization | NO-GO | Engineering CI is green, but operator, store and remaining provenance conditions are not complete. | Do not submit or publish until those conditions are met. |

## Decision

**Engineering validation: PASS for the exact v0.15.0 PR candidate ZIP. Public distribution: NOT AUTHORIZED.**

CI success does not establish interactive browser acceptance, legal clearance, store approval or real-world AI accuracy.
