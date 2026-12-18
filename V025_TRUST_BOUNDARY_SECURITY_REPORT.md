# PornGuard AI V025 — Trust Boundary Security Report

Date: 18 December 2026
Status: TESTED. Hardening added. No unnecessary blocking introduced.

## 1. Boundaries reviewed

| Boundary | Review result |
|---|---|
| Content script -> background message | Message fields are validated before use. `classify` needs a non-empty string URL <= 8192 chars; `classifyData` needs `data:image/...` <= 20 MB; `cachedVerdicts` URL list capped at 2000; invalid requests return `{error:"invalid-request"}`, never a verdict. |
| Background -> offscreen message | Offscreen listener rejects messages without `target:"offscreen"`, rejects senders whose `sender.url` is not `chrome-extension://` (content scripts run under the web page origin and cannot talk to offscreen directly; extension pages such as the self-test remain allowed), validates `bytes64`/`bytes` presence and size, normalizes mime/sensitivity type. Invalid bytes return `{error:"invalid-request"}`. |
| Provider result -> background | `validateProviderResult()` requires valid evidence schema, provider id matching `AI_CONFIG.provider`, model id matching `AI_CONFIG.model`, `verdictFromEvidence()` verdict agreement, and valid matching flat scores. Anything else is an error, never safe. |
| Evidence schema | Provider pattern check, unknown status/category/type rejected, NaN/Infinity/negative/>1 rejected, invalid boxes/dims rejected, size caps (256 regions, 256 classes, 65 KB JSON, circular objects rejected). |
| Cache/remembered verdicts | Versioned record required; provider/model/schema must match; 30-day expiry; timestamp validity; stored safe verdict rejected; corrupt map safe. |
| Stale asynchronous responses | Content script uses scan generation + retry budget (existing tests). Security test re-verifies generation gate: an old generation cannot apply a result after state changes. |
| Unknown model classes | `evidenceFromLabels` returns `status:"unsupported"` for an unknown label; `verdictFromEvidence` returns `unsupported-evidence`, never safe. |
| Error handling | Provider errors, malformed output, missing evidence, fetch failures, busy queue, init failure all return errors and never create a verdict. |
| Diagnostic privacy | No raw model scores or page URLs are added to diagnostics; existing `tools/v020_diagnostic_privacy.mjs` and browser privacy tests remain in the runner. |

## 2. Adversarial tests

`tools/v025_security_test.mjs`: **28 passed, 0 failed**, exit 0.

- 11 malformed messages (missing/empty/numeric/object/oversized URL,
  missing dataUrl, `javascript:` and `data:text/html` dataUrl, bad
  rememberMedia, unknown type): all return no verdict or an error.
- 5 forged `rememberMedia` results (flat legacy, evidence/verdict mismatch,
  unknown provider, unknown status, NaN score): all rejected (`ok:false`).
- Valid evidence `rememberMedia` still works (`ok:true`).
- `cachedVerdicts` with weird URL values, 5000 URLs, and a prototype-shaped
  JSON message: no crash, bounded, protection settings unchanged.
- Stale generation check: stale result ignored, current result applies.
- Offscreen listener: content-script sender rejected, empty bytes rejected
  with `invalid-request`, non-offscreen target ignored.

## 3. Residual risks / notes

- Any extension page (popup/options/diagnostics) runs in the same origin
  and can send internal messages. This is normal for MV3 extensions; those
  pages are part of the trusted extension package.
- Content script still trusts the background verdict strings
  (`explicit`/`suggestive`/`safe`) and treats everything else as uncertain
  (`validVerdict`); existing `content_test.mjs` covers unknown/malformed
  answers.
- No remote code, no telemetry, no external inference was added.
