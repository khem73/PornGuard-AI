# Sprint 36 Final Evidence Register

**Project:** PornGuard AI
**Sprint:** 36
**Branch:** fix/sprint29-final-ai-release-candidate
**Starting SHA:** 1ecc60c2677d831118a6242dd0c453873ff95405
**Report date:** 2026-12-21

## 1. Test results

| Test | Result |
|---|---|
| Chrome smoke | 17/17 pass |
| Edge smoke | 17/17 pass |
| AI acceptance (Edge) | 100/100 pass |
| Model-free (Edge) | 20/20 pass |
| Status (Edge) | 18/18 pass |
| Content (Edge) | 16/16 pass |
| Hardening (Edge) | 25/25 pass |
| Timeout recovery (Edge) | 4/14 (harness issue) |
| Lifecycle (Edge) | partial (memory persistence fails) |
| Security audit | PASS |
| Evaluation check | PASS |
| Manifest consistency | PASS |

## 2. Chrome AI acceptance

Not run (harness Edge-only).

## 3. Resource profiling

Partial. Cold/warm latency measured. Memory, CPU, P95/P99 not measured.

## 4. Vendored runtime integrity

Not documented. No version, checksums, or provenance.

## 5. Remaining blockers

- P1: Timeout recovery test harness (4/14).
- P1: Lifecycle test memory persistence.
- P1: Runtime model checksum (already implemented, verify with negative tests).
- P2: Chrome AI acceptance not run.
- P2: Vendored runtime not version-pinned.
- P2: Memory/CPU not measured.
- P2: Public suffix list completeness.