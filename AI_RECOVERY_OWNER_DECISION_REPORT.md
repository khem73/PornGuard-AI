# AI Recovery — Owner Decision Report

Date: 2026-12-19

## GO / CONDITIONAL / NO-GO per candidate

| Candidate | Verdict | Reason |
|-----------|---------|--------|
| NudeNet 320n (retain) | NO-GO | AGPL, no written permission, CSAM data findings. |
| OwenElliott xs | CONDITIONAL | MIT weights, tiny, browser evidence exists; but FP16 missing, NSFL under-represented, training data rights unverified. |
| Marqo-384 / Kanari / ICIJ | CONDITIONAL | Apache-2.0, clean export, binary only; training data rights unverified; browser unverified. |
| NotSoSafety nano | CONDITIONAL | Most browser-oriented, 10.2 MB FP16; preview quality, fails 2 safety gates. |
| Falconsai/AdamCodd/Freepik | NO-GO (as primary) | 86M+ params, 50-344 MB; too heavy. |
| EraX (YOLO11) | NO-GO | AGPL base licence conflict. |

## What the owner must approve before implementation

1. Choice of replacement model (or decision to retain NudeNet with permission).
2. Acceptance of the model's licence and training-data rights (or decision to accept AGPL).
3. Acceptance that the public build remains model-free until a model-backed candidate passes all gates.
4. Resources for browser benchmarking and (if path C) training.
5. Confirmation that no explicit benchmark data will be handled by the owner (minor).

## Recommendation

CONDITIONAL GO on path B (replace with permissive classifier), pending owner approval of a specific candidate and licence verification. No implementation until approval.