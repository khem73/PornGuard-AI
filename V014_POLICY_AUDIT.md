# v0.14 Policy Audit

Date: 15 December 2026
Scope: invalid score handling, remembered records, fresh results and threshold preservation.
Status of this audit: VERIFIED for the cases below. AI accuracy is NOT MEASURED.

---

## 1. Policy rules before and after

Thresholds did not change in v0.14:

| Sensitivity | Explicit threshold | Suggestive threshold |
| --- | --- | --- |
| `low` | 0.45 | 0.75 |
| `medium` | 0.30 | 0.60 |
| `high` | 0.18 | 0.45 |

The thresholds live in one place: `extension/policy.js` `SENSITIVITY`.
An unknown sensitivity, including a prototype name, falls back to `medium`.

## 2. Invalid score handling

`isScore(value)` accepts only a finite number from 0 to 1.
All other input is rejected as invalid, not treated as zero.

| Input | Result | Test evidence |
| --- | --- | --- |
| `NaN`, `Infinity`, `-Infinity` | Rejected | `policy_test.mjs` |
| Missing value, `null`, `undefined` | Rejected | `policy_test.mjs` |
| String, boolean, object, array | Rejected | `policy_test.mjs` |
| Negative value or value above 1 | Rejected | `policy_test.mjs` |
| 0 and 1 at the boundary | Accepted | `policy_test.mjs` |
| Threshold value itself | Accepted as the higher verdict | `policy_test.mjs` |
| Just below a threshold | Safe | `policy_test.mjs` |

`verdictFromScores` returns `{error: "invalid-score"}` for invalid input.
It never returns `safe` for invalid input.

`scoreVerdict` rejects:
- a label list that is not an array (`invalid-labels`);
- a label item that is null, an array, has no class, a number class or an empty class (`invalid-labels`);
- any label with an invalid score, including an ignored label (`invalid-score`);
- a mixed list where one label has a bad score (the whole answer is rejected).

## 3. Remembered records

`rememberedVerdict(entry, sensitivity)` accepts only:
- a plain object (not null, array, string or number);
- finite `explicit_score` and `suggestive_score` values in `0..1`;
- a stored verdict of `explicit` or `suggestive` (never `safe`);
- scores that map to a valid verdict at the chosen sensitivity.

Any other record returns `{error: "invalid-record"}`.

Background worker behaviour (`extension/background.js`):
- `loadMemory` loads only valid records. It drops corrupted records and saves the clean map.
- A malformed memory store object or array is cleared, not trusted.
- `remember` rejects invalid scores and a verdict that does not match the scores.
  It does not copy a bad score as zero.
- `classifyUrl` deletes an invalid remembered record and runs a fresh scan.
- `cachedVerdicts` omits invalid records and removes them from memory and disk.
- `freshResultError` checks a fresh result has valid scores, a valid verdict and scores that agree with that verdict.

| Scenario | Result | Status |
| --- | --- | --- |
| Corrupted records on disk | Dropped and rewritten without them | VERIFIED, `memory_test.mjs` phase 4 |
| Corrupted record requested again | Fresh scan runs; a new verdict is stored | VERIFIED, phase 4 |
| Malformed `rememberMedia` result | Rejected; nothing stored | VERIFIED, phase 4 |
| Memory store is an array | Cleared; no verdicts; count 0 | VERIFIED, phase 5 |
| Valid memory after browser restart | Kept; corrupted record removed | VERIFIED, `browser_lifecycle_report.json` |
| Valid record at new sensitivity | Re-scored correctly | VERIFIED, `memory_test.mjs` phase 2 |

## 4. Tests run

| Test | Result | Status |
| --- | --- | --- |
| `tools/policy_test.mjs` | 127 passed, 0 failed | VERIFIED |
| `tools/memory_test.mjs` phases 1 to 5 | 8, 8, 8, 13, 4 passed | VERIFIED |
| `tools/parity_test.py` | OK, math within 0.001 | VERIFIED |
| `tools/rules_test.mjs` | 68 passed, 0 failed | VERIFIED |
| Edge smoke | 17 of 17 | VERIFIED |

## 5. Known limits and not verified

- **Parity border case remains:** `suggestive-tall.jpg [low]` gives `suggestive` in
  the browser engine and `safe` in the Python detector. Scores are 0.7526 / 0.7454
  and sit on the threshold. This is the same known case as v0.13.0 and is not a
  regression.
- **AI precision and recall are NOT MEASURED.** No labelled picture set was used.
- **Chrome is NOT TESTED.** Only Edge 159.0.4402.55 was used.
- The tests use synthetic pictures and fixtures. No adult material is used.
- Suggestions for future work: measure model quality on a labelled set before any
  accuracy claim or version 0.15.0.
