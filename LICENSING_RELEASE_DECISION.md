# Licensing Release Decision — PornGuard AI

Audit date: 20 December 2026

Branch: `feature/licensing-clearance-strike`

Starting SHA: `78021db9391a9b6186b968f19d2f49793ad784c6`

Status: **NO PUBLIC MODEL-CONTAINING RELEASE IS APPROVED.**

This document is a decision record. It is not legal advice. The project owner
must make the final decisions.

## 1. Decision

- Preferred route: **Route A — NotSoSafety vision nano**.
- Fallback route: **Route C — Desert Ant Labs Moderator**.
- Last resort: **Route B — NudeNet 320n under AGPL-3.0**.
- Public model-containing release: **NO-GO** until the conditions in section 5
  are met.
- Model-free public beta: may continue separately. It does not ship model
  weights or ONNX Runtime files.
- Accuracy status: **BLOCKED or NOT RUN**. No accuracy claim may be made.

## 2. Ranking

| Rank | Route | Main reason |
|---|---|---|
| 1 | NotSoSafety vision nano | Published Apache-2.0 licence at pinned revision, local inference, no licence server, no copyleft source disclosure |
| 2 | Desert Ant Moderator | Vendor-backed licensed-data claim and free tier, but licence checks, API key, counting and privacy trade-offs |
| 3 | NudeNet 320n | Zero cost and AGPL alignment, but blocked by unresolved grant, data and commercial questions |

## 3. Candidate decision summary

| Candidate | Private development | Public redistribution | Future commercial product |
|---|---|---|---|
| NotSoSafety vision nano | CLEAR | CONDITIONALLY CLEAR | CONDITIONALLY CLEAR |
| NudeNet 320n | CONDITIONALLY CLEAR | BLOCKED | UNKNOWN |
| Desert Ant Moderator | CONDITIONALLY CLEAR | CONDITIONALLY CLEAR | CONDITIONALLY CLEAR |

## 4. Conditions for Route A to become the release route

1. Confirm revision `2b91a4a71e722fd2029d9a6d06f63022a8750fe5`.
2. Use only artifact `onnx/notsosafety-vision-nano.fp16.onnx`.
3. Verify SHA-256 `f5e9e6a4cd312119396c9e0755edfcdef6d0a941b3506e8cbffc1981c4bcdeba`
   and size 10,200,625 bytes before and after storage.
4. Verify metadata SHA-256
   `737fba747f998547546dea94e04afecffd503bfafe9d2777a6447c181f5e2e0f`.
5. Ship Apache-2.0 `LICENSE`.
6. Ship publisher `NOTICE`.
7. Ship or reference `CREDITS.jsonl.gz` with hash.
8. Preserve copyright and base-model notices.
9. Do not use publisher trademarks beyond origin description.
10. Do not add restrictions that conflict with Apache-2.0.
11. Obtain written confirmation of training-data rights and commercial
    redistribution, or complete qualified legal review.
12. Keep accuracy status as BLOCKED or NOT RUN until valid independent evidence
    exists.

## 5. Conditions for fallback to Route C

Use Route C only if Route A's training-data rights cannot be confirmed and the
project owner accepts the trade-offs.

Before integration, resolve:

1. Chrome and Edge Manifest V3 support.
2. Offscreen document support.
3. API-key protection in a public extension.
4. Behaviour without internet connectivity.
5. Licence-count impact for multiple browsers and installations.
6. Attribution placement.
7. Privacy notice updates for licence checks.
8. Terms review by an authorised adult project representative.

No account may be created, no terms accepted, no SDK downloaded or executed, and
no integration performed before that review.

## 6. Route B remains blocked

Route B may move to CONDITIONAL only after:

1. Written NudeNet confirmation for the exact SHA-256.
2. Written explanation of the PyPI MIT metadata.
3. Written Ultralytics position for the fine-tune.
4. Training-data provenance statement.
5. Review of the C3P risk.
6. Qualified legal review.

No such evidence exists today.

## 7. Outreach status

- NotSoCompany: draft prepared; not sent.
- NudeNet: existing issue #198 comment posted on 2026-12-20; no reply. No
  duplicate issue created. Follow-up held until 2027-01-03.
- Desert Ant: inquiry draft prepared; not sent.
- No external message was sent on behalf of the project owner.

## 8. No further model engineering

No further model engineering should proceed on the assumption that a disputed
model is cleared. The experimental NotSoSafety integration may continue only as
engineering preparation, not as a release decision. Public distribution remains
blocked until the conditions above are met.