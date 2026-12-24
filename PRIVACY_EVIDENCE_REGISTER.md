# Privacy evidence register — 0.16.0 AI-enabled review candidate

Scope: the model-backed 0.16.0 review candidate produced by
`tools/build_ai_review_candidate.py`. This register is candidate-specific;
it is not a published privacy policy, runtime network capture, legal opinion,
or distribution approval.

## Processing confirmed in candidate source

- Supported images and sampled video frames are processed locally by the
  bundled NotSoSafety model through ONNX Runtime Web in the offscreen document.
- To classify media, the extension may fetch bytes from the original media
  host without browser credentials. Media bytes and model outputs are not
  uploaded to a PornGuard-operated moderation service.
- Depending on enabled keyword settings, the extension may read the current
  page URL (including path, query and fragment), document title, and bounded
  visible text. These checks occur locally.
- Browser extension storage holds settings, user-created site and keyword
  rules, activity counters, protection state, and media-verdict memory keyed
  by media URL. The implementation applies a 30-day maximum age to verdict
  records.

## Network behavior confirmed in candidate configuration

- `REMOTE_BLOCKLIST_URL` is empty.
- `REMOTE_UPDATES_ENABLED` is false.
- `SIGNED_UPDATES_ENABLED` is false.
- No telemetry, analytics, or remote moderation endpoint is configured in the
  reviewed candidate source.
- Model and ONNX Runtime assets are bundled; model weights are not downloaded
  at runtime.
- Ordinary website requests and media retrieval from original media hosts may
  still occur.

## Permissions and scope

- The candidate uses `storage`, `declarativeNetRequest`, `alarms`, and
  `offscreen` permissions and broad `<all_urls>` host access.
- The broad host access supports page checks and media checks across sites.
  This remains a significant permission that requires store-policy review.
- No default adult-domain list is bundled; user-configured site and keyword
  rules remain available.

## Automated evidence

- `tools/ai_review_candidate_test.py` verifies candidate privacy wording,
  disabled remote-update configuration, absence of selected telemetry/stream
  APIs in project-owned packaged JavaScript, package/source correspondence,
  and that distribution authorization remains false.
- `tools/security_message_test.mjs` and
  `tools/manifest_security_test.mjs` are run in the candidate CI workflow.
- Exact candidate package inspection and Chrome/Edge acceptance are recorded
  in the corresponding GitHub Actions run and its artifacts.

## Open requirements

- Live Chrome and Edge network observation on clean profiles is still required
  to establish actual requests and redirects.
- Storage deletion, consent revocation, and retention behavior require
  dedicated runtime tests.
- Operator legal identity, address, privacy contact, support contact, and
  approved retention commitments are not yet supplied.
- Independent privacy/store review is still required before publication.

A static scan and automated test suite cannot establish the absence of every
possible network behavior or replace runtime observation and independent
review. Public distribution remains unauthorized.
