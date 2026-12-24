# Security and Privacy Audit — 0.16.0 AI Review Candidate

**Scope:** source-level engineering audit of the model-backed 0.16.0 review
candidate on `work/ai-production-candidate-20261224`.
**Status:** engineering controls improved; independent and live runtime review
remain OPEN. This document is not a legal opinion or publication approval.

## 1. Manifest permissions

The candidate declares `storage`, `declarativeNetRequest`, `alarms`, and
`offscreen`, with `<all_urls>` host permission and all-frame content scripts.

- `storage`: settings, user rules, onboarding consent, activity and media
  verdict memory.
- `declarativeNetRequest`: dynamic blocking rules. The packaged static adult
  ruleset is disabled and empty in this candidate.
- `alarms`: scheduled re-application/refresh of local rules. Remote blocklist
  and signed updates are disabled.
- `offscreen`: local ONNX Runtime WebAssembly inference.
- `<all_urls>`: automatic content-script operation and media retrieval across
  sites. This is broad access and remains a material store-review risk.
- `all_frames`: support for media embedded in frames. Narrowing this would
  reduce coverage.

No permission was removed in this phase because the current product behavior
uses these capabilities. This is a source usage assessment, not independent
approval that the permissions meet every store policy requirement.

## 2. Page information and local keyword processing

Keyword processing requires current privacy disclosure consent. The content
script now applies explicit limits:
- page URL text: 8,192 characters;
- document title: 2,000 characters;
- visible non-editable text: at most 5,000 text nodes and 100,000 characters
  total per scan.

Title and visible-text keyword functions independently check consent. The
visible-text reader uses a bounded Text-node substring operation rather than
copying an unbounded node value.

## 3. Media retrieval and network egress

The background media classifier rejects non-string, empty, over-8,192-character,
non-HTTP(S), and credential-bearing media URLs. Its media fetch uses
`credentials: "omit"`, `referrerPolicy: "no-referrer"`, and
`cache: "no-store"`. The browser may follow redirects. The browser acceptance harness now exercises
a controlled loopback HTTP redirect: it verifies a seeded cookie is available
to a normal page request, then confirms both extension media-fetch hops omit
Cookie and Referer. This is runtime evidence for that controlled path only;
real third-party host and full browser traffic observation remain required.

The pinned model and ONNX Runtime assets are loaded from extension-local URLs.
Remote blocklist and signed updates are disabled. The source inventory identifies
the page media fetch as the only intended candidate-originated external fetch.
This conclusion is static and must be verified by clean-profile Chrome/Edge
network capture.

## 4. Consent revocation and data deletion

The popup exposes a destructive "Clear all local data & revoke consent" action.
It is restricted to extension-owned pages. The handler:
- revokes consent before cleanup;
- waits for pending activity, model-memory loading and serialized media-memory
  writes;
- clears extension local storage and retains only disabled settings plus an
  unaccepted onboarding state;
- removes dynamic and session DNR rules; and
- clears the scheduled local-rules alarm.

A user must review and accept the privacy disclosure again before protection
resumes. The narrower "Clear media memory" control remains available.

The browser acceptance harness now exercises this operation and checks
revocation, disabled settings, removal of activity/media-memory keys, and a
post-revocation classification skip. CI execution is required before this
candidate receives a runtime-test PASS.

## 5. Message and content security

- Privileged runtime messages pass through centralized message validation.
- The destructive clear-data message is extension-page-only.
- Existing message-boundary and manifest-security regression suites remain in
  the candidate workflow.
- The exact-package suite checks media URL validation, credential/referrer
  controls, consent guards, text limits, remote-update flags and selected
  telemetry/stream API absence.

## 6. Open findings and release gates

1. The controlled loopback redirect test does not replace live Chrome/Edge
   network capture against real third-party media hosts.
2. Full browser traffic and redirect-chain review remain required.
3. Pending-fetch revocation and late-write behavior need runtime verification.
4. Storage deletion must be verified across extension and browser restart.
5. Broad host permissions require independent store-policy review.
6. Operator legal identity, address, support/privacy contacts and final
   retention commitments remain missing.
7. Independent privacy/security review remains required.

No source-level scan proves the absence of every possible runtime request.
Public distribution remains unauthorized.
