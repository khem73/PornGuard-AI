# PornGuard AI V023 — Final Performance Review

Date: 17 December 2026
Status: REVIEW. No new experiments beyond existing data.

## 1. Comparable vs not comparable

- Model-free startup, popup, options: measured in browser_status/smoke tests. Comparable across runs on same machine.
- Domain-rule installation, 200-entry import/export, backup/restore: covered by V019/V020 tests. Comparable.
- AI inference latency (NudeNet/Owen/Nano): measured in V015/V016 with different scripts; not directly comparable across candidates (different inputs/preprocessing). Flagged as PARTIALLY VERIFIED.
- Memory: total Edge process tree includes browser overhead; incremental model memory not reliably isolated.

## 2. Measured (existing)

- Model-free build: no offscreen AI page; unavailable returns immediately.
- 200-entry cap enforced; import/export round-trip verified.
- Backup/restore round-trip across profiles verified.
- Diagnostic generation: local, no network.

## 3. Not measured

- Incremental model memory for Nano (estimated only).
- WebGPU performance (not available in headless Edge env).
- Cross-hardware comparison.

## 4. Conclusion

Model-free product performance is acceptable for internal demo. AI performance remains NOT MEASURED for production. Status: PARTIALLY VERIFIED.
