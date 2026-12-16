# v0.15 Model Decision Matrix

Date: 16 December 2026
Status: **R6 RECOMMENDATION FOR REVIEW. NO FINAL MODEL REPLACEMENT DECISION IS
APPROVED. Production extension, model, thresholds, manifest and ZIPs are
unchanged. Stop here and wait for the project owner.**

Scope: R0–R6 research for the frozen v0.14.1 baseline and two primary
candidates. Evidence reports:

- `V015_MODEL_LICENSE_AUDIT.md`
- `V015_MODEL_TECHNICAL_COMPARISON.md`
- `V015_EDGE_FEASIBILITY_REPORT.md`
- `V015_MODEL_PERFORMANCE_REPORT.md`
- `V015_MODEL_MIGRATION_PROPOSAL.md`
- `V015_MODEL_LEARNING_GUIDE.md`
- `tools/model_research/catalog.json`, `metadata_report.json`,
  `edge_feasibility_report.json`

---

## 1. Decision matrix

| Criterion | NudeNet 320n (current baseline) | OwenElliott XS | Marqo 384 (ONNX export) |
| --- | --- | --- | --- |
| Weight licence | **UNRESOLVED**: AGPL-3.0 evidence vs PyPI MIT metadata | MIT (clear licence file) | Apache-2.0 declared; no source LICENSE file |
| Base / architecture licence | Ultralytics YOLOv8n; AGPL-3.0 or paid Enterprise | Apache-2.0 (SwiftFormer/timm) | Apache-2.0 (ViT/timm) |
| ONNX export licence | Same unresolved file | MIT repository artifact | Apache-2.0 third-party export; chain needs confirmation |
| Training-data provenance | Not public; unresolved | Proprietary ~320k web-scraped; unresolved | Proprietary 220k scraped; unresolved |
| Commercial redistribution (engineering view) | **BLOCKED / unresolved** | Declared MIT allows with notices; **NOT CLEARED** until legal review | Declared Apache-2.0 allows with notices; **NOT CLEARED** until legal review |
| Model type | Object detector (18 labels + boxes) | Image classifier (NSFL/NSFW/SFW) | Image classifier (nsfw/safe) |
| Model size | 12,150,158 B | 13,137,569 B (+0.99 MB) | 22,450,633 B (+10.30 MB) |
| Edge ONNX Runtime Web WASM load/inference | Existing baseline (already verified in earlier work) | **PASS** in Edge 159 (3/3 runs, 100-scan stability) | **PASS** in Edge 159 (3/3 runs, 100-scan stability) |
| Cold start (median) | 2156.3 ms (archived M4) | 543.3 ms | 922.7 ms |
| Warm inference (median) | 279.1 ms (archived M4) | 80.25 ms | 452.85 ms |
| Peak memory (median) | 1051.3 MB (archived M4) | 947.8 MB | 1014.4 MB |
| Provisional 20% performance reference (approximate) | Baseline | **PASS** all measured metrics | **FAIL** warm median/max, wide and tall: +62%/+55%/+35%/+37% |
| Benign fixture FPR (120 harmless synthetic drawings; illustrative thresholds only) | Existing Track A report: 1.67% / 4.17% / 5.00% at approved low/medium/high point estimates | P(NSFW) ≥ 0.5: 2/120 = 1.67%; ≥ 0.3: 4.17%; ≥ 0.2: 8.33%; combined ≥ 0.5: 2.50% | P(nsfw) ≥ 0.5: 22/120 = 18.33%; ≥ 0.3: 26.67%; ≥ 0.7: 14.17%; concentrated in skin-tone abstract and shape groups |
| Precision / recall / TP / FN / FNR | NOT MEASURED | NOT MEASURED | NOT MEASURED |
| Blur compatibility | Whole-element blur today; boxes only used inside engine.js for scoring | Compatible with whole-element blur; needs new policy/memory schema | Compatible with whole-element blur; needs new policy/memory schema |
| Status | **UNRESOLVED / BLOCKED / PROFESSIONAL REVIEW** | **LICENSING REVIEW REQUIRED** | **LICENSING REVIEW REQUIRED** |

Vendor accuracy numbers (OwenElliott 97.76% XS; Marqo 98.56%) are **NOT
VERIFIED** by us and do not drive this matrix. Harmless-fixture FPR is not
real-world accuracy; a model with a lower FPR on harmless drawings is not
proven more accurate on real content.

---

## 2. GO / NO-GO recommendation

| Option | Recommendation | Reason |
| --- | --- | --- |
| **Keep NudeNet 320n frozen** | **RETAIN for now; do not build a new public package** | It is the only model already integrated and evaluated, but its weight licence and redistribution status remain **UNRESOLVED / BLOCKED**. Keep v0.14.1 and history unchanged. Written clarification drafts remain NOT SENT; no response received; silence is not permission. |
| **OwenElliott/image-safety-classifier-xs** | **CONDITIONAL GO for further research/evaluation only. NO-GO for production replacement now.** | Technically strongest candidate on this research: MIT weight licence with explicit licence file, Apache-2.0 base notice included, 224×224 SwiftFormer, passes Edge load/inference/stability, passes provisional performance reference comfortably in the research probe, and has the lowest benign-fixture FPR among the two at illustrative thresholds. Still blocked by unresolved training-data rights (**LICENSING REVIEW REQUIRED**), product decisions on NSFL/suggestive behaviour, and the need for calibrated thresholds on a governed dataset. |
| **Marqo/nsfw-image-detection-384 (ONNX export)** | **NO-GO for replacement now; reject as near-term candidate.** | Technically loads and runs in Edge, but fails the provisional performance reference on warm median (+62%), warm max, wide and tall; has high false-positive rates on harmless synthetic drawings (18.33% at threshold 0.5, 93.75% of skin-tone abstract slice); licence is only declared in the card with no source LICENSE file; ONNX export provenance chain goes through an intermediate third-party repository; training-data rights unresolved. Keep the record; do not spend more implementation time on it unless conditions change. |

**No production model replacement, threshold change, packaging or release is
approved.** This is a recommendation for the project owner to review.

---

## 3. What would be needed before revisiting OwenElliott

1. **Legal gate:** qualified legal review of training-data provenance and
   rights for a free, advertising-supported public extension; confirm notices
   (MIT copyright + Apache-2.0 SwiftFormer/timm + ONNX Runtime MIT + project
   AGPL-3.0). Until then it stays `LICENSING REVIEW REQUIRED`.
2. **Product gate:** decide whether NSFL (gore) is in scope; whether a
   separate “suggestive” band is kept or the verdict becomes a single blur
   gate; confirm whole-element blur and reveal behaviour; update product text
   so no claim is misleading.
3. **Evaluation gate:** create a separately approved governed dataset and
   calibration plan for threshold mapping. Track A shows benign false-positive
   behaviour only; precision and recall are **NOT MEASURED**. Do not tune
   thresholds now.
4. **Architecture gate:** implement the adapter → normalised output → shared
   policy → browser response design in a separately approved change; keep
   memory records versioned; rerun all regression tests and Edge tests.
5. **Release gate:** separate approval of a new version, manifest, build,
   notices inside the package and package size. Frozen v0.14.1 and historical
   ZIPs must stay unchanged.

## 4. What would change the Marqo recommendation

Only if all of these happen: OwenElliott is rejected on legal grounds; the
Marqo source LICENSE text and third-party export chain are confirmed;
training-data rights pass legal review; a separately approved performance
budget accepts about 1.6× warm median; and a governed evaluation shows
acceptable false-positive and recall behaviour without harmful tuning. Not
planned in this phase.

---

## 5. Long-term architecture proposals (not implemented here)

- `V015_DOMAIN_INTELLIGENCE.md` covers the requested direction: multiple
  licensed domain sources, reliable updates, signed update packages, rollback,
  domain classification, URL/page metadata signals, local keyword filtering,
  local image analysis, separate video investigation, explicit unknown and
  uncertain states, false-positive reporting/review, and privacy-preserving
  user reports. It rejects unrestricted crawling, browsing-history collection
  and cloud scanning; unknown domains are not labelled safe and not all
  blocked by default.
- `V015_ACCOUNTABILITY_PROTECTED_MODE.md` covers the requested feasibility:
  Accountability Center, trusted-person approval, time-limited approvals,
  delayed setting changes, long confirmation phrases as friction (not
  security), administrator-managed Edge installation, InPrivate and Guest
  restrictions through supported policies, standard Windows accounts,
  accurate protected/unprotected status, and legitimate recovery. Supported
  Microsoft mechanisms only; no hidden persistence, password theft or
  unauthorised registry edits.

Both remain **PROPOSED / NOT IMPLEMENTED**. No advertising code, crawling,
telemetry, new permissions or cloud AI was added.

---

## 6. Checks run for R0–R6

- Repository root verified as `guardian/`; clean tree at start
  (`436d572`, tag `v0.14.1`).
- Frozen model SHA-256 `c15d8273…0f0f` and v0.14.1 ZIP SHA-256
  `e259b0e5…cd0d` unchanged at the end.
- Candidate hashes and sizes verified against pinned catalog entries and
  export `SHA256SUMS`.
- `inspect_models.py`: PASS for baseline and both candidates.
- `edge_feasibility.py --runs 3 --scans 100`: exit 0; both candidates PASS
  load/inference; 120 harmless fixtures scored 3 times each; fixture folder
  deleted.
- `python tools/model_research/tests.py`: **232 PASS, 0 FAIL, exit 0.**
- No production extension, model, threshold, manifest or ZIP changed. No v0.15
  or v0.16 ZIP exists. No model weights tracked in Git (weights stayed in a
  temporary folder outside the repository).

---

## 7. Status summary

| Milestone | Status |
| --- | --- |
| R0 Baseline verification | **VERIFIED** |
| R1 Model licensing due diligence | **VERIFIED for evidence; both candidates LICENSING REVIEW REQUIRED** |
| R2 Isolated research setup | **VERIFIED** (`tools/model_research/`, no production edits, weights outside Git) |
| R3 Candidate inference in real Edge | **VERIFIED** (both candidates load and infer in Edge 159 WASM) |
| R4 Technical/performance comparison | **VERIFIED for measured items**; precision/recall **NOT MEASURED**; vendor accuracy **NOT VERIFIED** |
| R5 Architecture/migration assessment | **PROPOSED** (migration proposal, no code) |
| R6 Final reports and recommendation | **VERIFIED for documents; recommendation awaits project owner approval** |

**Final recommendation: retain NudeNet frozen, investigate OwenElliott XS
further only after legal/provenance review and product decisions, reject Marqo
384 as a near-term replacement. No production change until separate approval.**
