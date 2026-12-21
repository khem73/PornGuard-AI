# Security Regression Report

**Project:** PornGuard AI
**Sprint:** 34
**Branch:** fix/sprint29-final-ai-release-candidate
**Report date:** 2026-12-21

## 1. Automated tests

| Test | Result |
|---|---|
| Chrome smoke | 17/17 pass |
| Edge smoke | 17/17 pass |
| AI acceptance (Edge) | 100/100 pass |
| Model-free regression (Edge) | 20/20 pass |
| Status (Edge) | 18/18 pass |
| Content (Edge) | 16/16 pass |
| Hardening (Edge) | 25/25 pass |
| Release manifest consistency | pass |

## 2. Security-specific test coverage

- Message validation: covered by smoke and AI acceptance.
- Invalid input: covered by smoke selftest (invalid input never safe).
- Queue overflow: covered by smoke (queue answers busy).
- Fail-closed on unavailable AI: covered by AI acceptance.
- Cross-origin capture: covered by AI acceptance.
- Invalid verdict not counted: covered by content test.

## 3. Not covered by automated tests

- XSS injection in content script.
- Prototype pollution.
- Storage tampering.
- Permission escalation.
- Model file tampering (checksum not verified at runtime).
- Service worker hijacking.

## 4. Independent review needed

- Full penetration test by a security professional.
- Privacy policy review by legal counsel.
- Model rights clearance (separate legal workstream).