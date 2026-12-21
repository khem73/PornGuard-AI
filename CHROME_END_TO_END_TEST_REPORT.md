# Chrome End-to-End Test Report

**Project:** PornGuard AI
**Sprint:** 33
**Branch:** fix/sprint29-final-ai-release-candidate
**Report date:** 2026-12-21
**Browser:** Google Chrome 159.0.8154.113
**OS:** Windows 10/11 (x86-64)
**Extension version:** 0.14.2

## 1. Test results

| Test | Result |
|---|---|
| Smoke (installation, init, rules, AI, queue, selftest) | 17/17 pass |
| AI acceptance | not run on Chrome (Edge-only harness) |
| Model-free regression | not run on Chrome (Edge-only harness) |

## 2. Chrome-specific findings

- Cold start: 179.6 ms (slower than Edge 97.3 ms).
- Warm median: 198.55 ms (slower than Edge 100.25 ms).
- Execution provider: wasm. Threads: 1.
- No Chrome-specific failures.

## 3. Limitations

- AI acceptance and model-free tests use Edge-only harnesses. Chrome equivalents were not run in this sprint.
- The smoke test covers installation, rule matching, redirect, queue, and AI selftest but not the full DOM→blur pipeline on a real page with multiple images.