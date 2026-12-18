# PornGuard AI V025 — Next Phase Roadmap (V026)

Date: 18 December 2026

## Recommended V026 plan: Controlled provider integration preparation
(no real model selection yet unless the rights gate clears)

1. **Rights gate decision**
   - Record written answers on licensing/provenance for any candidate
     (Owen XS training data; Nano fair use/preview; NudeNet AGPL/MIT).
   - If no candidate clears, keep NudeNet as the production baseline and
     do not change `ai_config.js`.

2. **Provider loading seam**
   - Refactor `offscreen.js` provider import to a small provider registry /
     `AI_CONFIG.provider` switch (e.g. lazy `import()` map) so a future
     approved adapter can be selected without editing offscreen logic.
   - Add tests that selection rejects unknown provider ids.

3. **Conformance adoption**
   - Make `runProviderConformance()` required for every adapter PR,
     including a real adapter wrapper for NudeNet (currently the mock
     adapter is tested; add a NudeNet adapter conformance variant using
     synthetic raw tensors).

4. **Policy mapping for a candidate (only if approved)**
   - Separate research mapping from approved thresholds.
   - New sensitivity thresholds require an explicit change document and
     golden tests; never reuse NudeNet thresholds for another model.

5. **Browser/pipeline coverage**
   - Extend the temp-build pipeline harness to a real Edge browser run if
     needed for offscreen disposal and worker restart.
   - Add a conformance check for a provider that fails after load and then
     recovers in a real browser.

6. **Cache**
   - Keep versioned cache; if a new model becomes default, make sure old
     NudeNet records are dropped and rescanned (already tested).
   - Consider explicit cache clear option in settings (optional).

7. **Performance**
   - Run a real 5-run alternating benchmark only after a candidate is
     approved; compare only under the same environment/method.
   - Measure queue wait and completion in the real Edge path.

8. **Documentation**
   - Keep the learning guide and evidence schema audit current when a real
     adapter is added.

Do not integrate a real model, download weights, change thresholds, publish
a ZIP, or push until the user approves and the rights gate passes.
