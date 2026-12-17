# v0.15 Next-Phase Plan: Licensing Resolution and Final Model Selection

Date: 17 December 2026
Status: **PROPOSED / NOT APPROVED / NOT IMPLEMENTED. PLANNING ONLY.**
Research results come from the accepted Owen XS qualification and earlier
R0–R6 research. No new model download was made. No production file, threshold,
model, manifest or ZIP was changed. No external request was sent and no licence
was purchased.

Owen XS remains **LICENSING REVIEW REQUIRED — NOT CLEARED FOR PUBLIC
REDISTRIBUTION**. NudeNet 320n remains **UNRESOLVED / BLOCKED / PROFESSIONAL
REVIEW** for a new public package. Frozen v0.14.1 stays unchanged.

---

## 1. What problem is being investigated

PornGuard AI needs a final model-selection decision, but no current option is
cleared for a new public advertising-supported package:

- **NudeNet 320n (current, frozen v0.14.1):** an integrated object detector.
  The exact weight licence is unresolved (AGPL-3.0 evidence conflicts with PyPI
  MIT metadata), and the Ultralytics YOLOv8n relationship, training-data
  provenance and advertising obligations need review.
- **Owen XS:** completed research-only qualification. It is the strongest
  technical candidate measured so far, with an MIT weight licence and an
  Apache-2.0 base. It is blocked by unresolved training-data rights and open
  product decisions.
- **Other permissively licensed alternatives:** earlier metadata comparison
  only. None was downloaded, tested or approved.

This plan sets the order of work to resolve licensing and make one final
decision. It does not perform that work.

## 2. Programming / evidence concepts

- **Gate:** a condition that must pass before the next step can start.
- **Entry and exit criteria:** what must be true to start or finish a phase.
- **Parallel tracks:** legal work on NudeNet and Owen XS can run at the same
  time. No track changes production.
- **Decision record:** one short document that states the chosen option, the
  evidence used, rejected options, conditions and next approvals.
- **No evidence, no decision:** silence, an unanswered request or a vendor
  accuracy number is not proof of rights or quality.

## 3. Options to compare

| Option | What must be true before selection | Technical and product impact | Current status |
| --- | --- | --- | --- |
| **A. Retain NudeNet 320n** (detector) | Written licence confirmation for the exact file (AGPL-3.0 vs MIT); Ultralytics relationship clarified; advertising-supported distribution and source duties answered; training-data provenance reviewed by qualified counsel; notices ready for a future package. No paid licence without approval. | Already integrated in frozen v0.14.1. No adapter, policy or threshold migration. Existing thresholds stay as they are. The v0.14.1 ZIP lacks licence and notice files inside the package; fix only in a future approved package. No new public package until rights are resolved. | **UNRESOLVED / BLOCKED / PROFESSIONAL REVIEW** |
| **B. Use Owen XS** (classifier) | Written answers to RH-1 to RH-9 and legal review LR-1 to LR-8 permit distribution; reviewed notices for MIT, Apache-2.0 SwiftFormer/timm, ONNX Runtime Web MIT and project AGPL-3.0; product decisions on NSFL/gore, suggestive band and wording; governed evaluation and calibrated thresholds; separate migration approval. | New adapter → evidence → policy flow; classifier instead of detector; new score mapping and thresholds (NudeNet thresholds cannot be reused); versioned memory records; +0.99 MB model file. Whole-element blur stays unchanged. | **LICENSING REVIEW REQUIRED**; research accepted, no production integration |
| **C. Investigate another permissively licensed alternative** (if needed) | Trigger only if A and B cannot pass the legal gate, or the project owner rejects both. First a bounded metadata-only screen with approval; legal review before any download or technical test; permissive licence covering the exact weight file; compatible base licence; usable training-data provenance; browser-viable ONNX or approved conversion; fit for product categories. | Depends on the candidate. Any classifier needs a new adapter, policy, calibration, memory schema and tests. | **NOT TESTED / NOT APPROVED** |

For option C, `V015_ALTERNATIVE_MODEL_COMPARISON.md` is the starting list. No
candidate there was downloaded or tested. Marqo 384 was already rejected as a
near-term candidate because of slower warm inference and higher harmless-fixture
false positives. Reopen it only if conditions change.

## 4. Work sequence

### Phase 1 — Freeze and prepare (current; planning only)

- Keep v0.14.1, the NudeNet model, manifest, thresholds, memory format and
  historical ZIPs unchanged.
- Keep the clean working tree and existing commits.
- Question lists are ready: NudeNet drafts in
  `V015_LICENSING_CLARIFICATION_REQUESTS.md`; Owen XS list in
  `V015_OWEN_LICENSE_RESOLUTION.md` section 11.
- **Exit:** the project owner reviews this plan and decides which external
  contacts, if any, are approved.

### Phase 2 — Licensing evidence (parallel tracks, no downloads)

- **Track A — NudeNet:** after approval, send the two written requests to the
  NudeNet rights holder and Ultralytics. Record replies verbatim. Clarify the
  exact file licence, PyPI MIT conflict, Ultralytics relationship, AGPL and
  advertising obligations, corresponding source, training data and notices. Do
  not purchase a licence.
- **Track B — Owen XS:** after approval, send questions RH-1 to RH-9 to Owen
  Elliott. Record replies verbatim. Give the report, repository evidence and
  answers to qualified counsel for LR-1 to LR-8.
- **Track C — Alternative screen (only if triggered):** metadata-only review
  under separate approval. No weight download.
- **Exit:** written answers for each active track, or a recorded "no reply"
  after a reasonable waiting period. No reply means not permission.

### Phase 3 — Legal gate and option status

For each active option, record one result:

- **CLEARED:** written evidence and a qualified legal opinion allow
  distribution in the free ad-supported Edge extension, and notice duties are
  known.
- **CONDITIONAL:** distribution is allowed only after named conditions are met.
  Record the exact conditions.
- **BLOCKED:** evidence does not allow distribution, or no answer exists.

**Exit:** at least one option is CLEARED or CONDITIONAL, or all active options
are BLOCKED. A CONDITIONAL option cannot proceed until its conditions are
accepted and met.

### Phase 4 — Technical and product confirmation for cleared options only

- **NudeNet:** confirm current tests and release checks pass; list exact notice
  additions for a future approved package. No model or threshold change.
- **Owen XS:** project-owner decisions on NSFL/gore scope, suggestive band,
  whole-element blur and wording; separately approved governed evaluation and
  calibration plan; precision, recall, TP, FN and FNR remain NOT MEASURED until
  that evaluation; then separately approved migration implementation and tests.
- **Alternative:** only after legal clearance and approval, download pinned
  weights to a temporary folder outside the repository. Verify hash, test the
  output contract and Edge performance on harmless fixtures, and compare with
  the baseline. Do not train or tune thresholds here.
- **Exit:** named conditions met and evidence recorded.

### Phase 5 — Final model-selection decision

Compare the remaining options with the same criteria and record one decision:

1. retain NudeNet if its rights are resolved and its model stays fit;
2. use Owen XS if its rights and product/calibration gates are resolved;
3. investigate another permissively licensed alternative if needed;
4. if no option is cleared, keep v0.14.1 frozen and do not publish a new public
   package until an option clears.

The decision record must state: the chosen option or "no new package"; legal
evidence references; conditions; rejected options and why; and the required
next approval. No implementation starts from this plan alone.

## 5. Comparison criteria for the final decision

| Criterion | NudeNet 320n | Owen XS | Another alternative |
| --- | --- | --- | --- |
| Rights-holder written answers | NOT OBTAINED | NOT OBTAINED | NOT STARTED |
| Exact weight licence | UNRESOLVED (AGPL vs MIT) | MIT weights; ONNX PARTIALLY VERIFIED | NOT REVIEWED |
| Base licence | Ultralytics YOLOv8n unresolved | Apache-2.0 VERIFIED | NOT REVIEWED |
| Training-data rights | UNRESOLVED | UNRESOLVED | NOT REVIEWED |
| Commercial ad-supported redistribution | BLOCKED | NOT CLEARED | NOT REVIEWED |
| Technical readiness | Integrated frozen baseline | Research qualified, not integrated | NOT TESTED |
| Policy and thresholds | Existing frozen thresholds | New calibration required; none approved | Unknown |
| Measured performance | Archived baseline plus same-script comparison | Same-script benchmark complete | NOT MEASURED |
| Precision / recall | NOT MEASURED | NOT MEASURED | NOT MEASURED |

Weights for the decision: the **legal gate is pass/fail first**. Among cleared
options, compare product change, measured Edge performance, package size,
calibration burden and remaining conditions. Vendor accuracy claims are not
evidence. Harmless-fixture false positives are not real-world accuracy.

## 6. Gates summary

| Gate | Pass condition | Status |
| --- | --- | --- |
| G0 Research freeze and clean tree | Production files unchanged; frozen hashes match. | **VERIFIED** |
| G1 Rights-holder written answers | Answers on record for each active option. | **NOT STARTED** — no requests sent |
| G2 Qualified legal review | Written opinion answers LR-1 to LR-8 and the NudeNet equivalent. | **NOT STARTED** |
| G3 Notice package | Reviewed text for all components inside a future package. | **PROPOSED** |
| G4 Product decisions for Owen | NSFL/gore, suggestive band and wording decided. | **OPEN** |
| G5 Governed evaluation and calibration | Approved dataset; thresholds calibrated and approved. | **NOT STARTED** — precision/recall NOT MEASURED |
| G6 Migration implementation | Separately approved code and tests, including Edge tests. | **NOT APPROVED** |
| G7 Final decision | Project-owner signed decision record. | **NOT DECIDED** |

## 7. Stop conditions and rules

1. Do not send any external request without project-owner approval.
2. Do not purchase a licence or accept a paid offer without approval.
3. Do not download model weights for another alternative without approval.
4. Silence or no reply is not permission.
5. Do not change v0.14.1, the NudeNet model, thresholds, manifest, memory
   format or historical ZIPs.
6. Do not start Owen XS or alternative integration before all gates pass.
7. Stop and report if replies conflict, if a rights holder offers a paid
   licence, or if legal review finds an unresolvable risk.
8. Keep weights and images out of Git. Use temporary folders outside the
   repository.

## 8. What remains uncertain

- The exact NudeNet licence, the Ultralytics relationship and the advertising
  obligations.
- Owen XS training-data rights and what evidence can close them.
- Whether either rights holder will reply, and when.
- Legal requirements in the target jurisdictions. This plan is not legal
  advice.
- Whether another permissive alternative is viable. It has not moved past
  metadata review.
- Product scope for NSFL/gore and the suggestive band.
- Real-world accuracy, precision, recall and calibration for every option.
  These are NOT MEASURED for Owen XS and the alternatives.
- Whether a new public package can be distributed at all if every option
  remains blocked.

## 9. What changed in this phase

- Added this research-only plan.
- Added section 11 to `V015_OWEN_LICENSE_RESOLUTION.md` with the final
  rights-holder and legal-review questions.
- Added worked examples to `V015_OWEN_LEARNING_GUIDE.md`.
- Added document checks in `tools/model_research/owen_tests.py` and listed this
  plan in `tools/model_research/README.md`.
- No production file, model, threshold, manifest or ZIP changed. No external
  request sent. No model download or purchase was made.

## 10. How to check the records

Run from `guardian/`:

```bash
python tools/model_research/owen_tests.py
python tools/model_research/tests.py
bun tools/model_research/owen_scoring_test.mjs
python build.py check
```
