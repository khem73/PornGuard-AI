# Privacy Evidence Register — 0.16.0 AI Review Candidate

**Scope:** model-backed 0.16.0 review candidate. This register describes source
and automated evidence for the candidate only. It is not a published privacy
policy, live network capture, legal opinion, or publication authorization.

## Data processed locally

- Supported images and sampled video frames are retrieved from their original
  HTTP(S) media URLs and classified locally by the bundled NotSoSafety model
  through ONNX Runtime Web in the offscreen document.
- The media fetch rejects non-HTTP(S) schemes, credential-bearing URLs, and
  URLs longer than 8,192 characters. Fetch uses omitted browser credentials,
  no referrer, and no-store caching. Redirects may be followed.
- Depending on enabled user keyword rules, the content script inspects the
  current URL (up to 8,192 characters), document title (up to 2,000
  characters), and visible non-editable page text (up to 100,000 characters
  across at most 5,000 text nodes per scan). Keyword processing requires
  current privacy disclosure consent and occurs locally.
- Page text, page URL and title are not sent to a PornGuard-operated service.

## Local storage and deletion

The extension stores settings, user-created site and keyword rules, activity
counters, protection state, and media-verdict memory keyed by media URL.
Verdict records are treated as expired after a maximum age of 30 days.

The popup now exposes an explicit **Clear all local data & revoke consent**
action. It:
- revokes privacy consent before cleanup;
- waits for pending activity, model-memory loading and serialized memory
  writes;
- clears extension local storage and then retains only a minimal disabled
  settings record plus an unaccepted onboarding record;
- removes dynamic and session DNR rules;
- clears the periodic local rules alarm; and
- leaves protection disabled until the user reviews and accepts the disclosure
  again.

The popup's existing Clear media memory action remains a narrower operation.

## Network and permissions

- The candidate has an empty remote blocklist URL; remote blocklist and signed
  updates are disabled.
- The only source-identified external request is the media fetch from
  `extension/background.js::classifyUrl()`. Other identified fetches use
  extension-local URLs or data URLs.
- No telemetry, analytics or remote moderation endpoint is configured in
  project-owned candidate source.
- Manifest permissions are `storage`, `declarativeNetRequest`, `alarms`,
  and `offscreen`; host permission and content-script match scope are
  `<all_urls>`. The broad host scope supports automatic protection and media
  retrieval across sites. It remains a significant permission requiring
  store-policy review.
- The `alarms` permission is used to re-apply/refresh local rules on a
  12-hour schedule; remote list updates remain disabled.

## Automated checks added or updated

- Exact-package test verifies URL scheme/length/userinfo guards, credential
  omission, no-referrer and no-store fetch options.
- Exact-package test verifies URL/title/visible-text character limits and
  consent guards on title and visible-text keyword scans.
- Message-boundary test verifies the destructive clear-data action is accepted
  only from extension-owned pages, not web pages or content scripts.
- Chrome/Edge package acceptance now runs a controlled loopback HTTP redirect
  test: it verifies that a normal page request can send a seeded cookie, while
  both extension media-fetch hops omit Cookie and Referer.
- Chrome/Edge package acceptance now invokes the clear-data action and checks
  that consent is false, protection settings are disabled, media/activity
  storage keys are absent, and a post-revocation classify request is skipped.
- Existing message-boundary, manifest-security, exact package/source mapping,
  model hash, and browser acceptance checks remain in the workflow.

## Still required — not established by static tests

1. Live Chrome and Edge network observation on clean profiles against a real
   third-party media host, beyond the controlled loopback redirect test.
2. A pending-fetch revocation test proving no request is started after consent
   is withdrawn and no late result is persisted.
3. Runtime storage-deletion verification across extension restart and browser
   restart, including dynamic/session rules and all storage keys.
4. Independent review of actual network behavior, the broad host permission,
   privacy disclosures and store policy.
5. Operator legal identity, address, privacy contact, support contact and
   approved retention commitments.

A static scan or CI test cannot establish the absence of every possible
network request. Public distribution remains unauthorized.
