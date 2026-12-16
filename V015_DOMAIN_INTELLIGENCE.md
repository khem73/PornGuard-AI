# v0.15 Future Domain and Content Detection Architecture

Date: 16 December 2026
Status: **architecture documentation only. NOT STARTED. No detection code,
crawler, dataset or permission is added in v0.15.**
Ambition: broad and continually improving coverage of adult-content websites,
including newly appearing domains. **No system can guarantee detection of every
new website.** This plan must never be described as universal protection.

---

## 1. Layers

### A. Domain intelligence (license-safe list pipeline)

Goal: fresher and broader domain coverage from several reputable, appropriately
licensed sources, with safe updates.

- **Sources:** keep the two current free sources (StevenBlack porn-only, oisd
  nsfw). Add more only after a licence and quality review. Each source keeps its
  name, URL, licence, fetch time and entry count in metadata.
- **Refresh:** scheduled update (for example daily or every 12 hours) from a
  signed manifest on the project site, with compact deltas when possible.
- **Duplicates and stale entries:** normalise domain case, strip `www.`, merge
  duplicates, track source priority, expire entries that disappear from all
  sources, and keep a small allowlist so false positives can be fixed fast.
- **False-positive review:** a review queue for reported domains; a domain can
  be marked unsafe to block while it is checked; keep a published change log.
- **Signed updates:** the update file carries a version, entry count, SHA-256
  and a digital signature (for example Ed25519). The extension pins the public
  key and refuses unsigned, undersized or malformed updates. Data only, never
  code.
- **Rollback:** keep the last known good list inside the package and a previous
  copy in storage. If an update fails a shape check, is too small, or causes a
  sudden jump in blocks, keep or restore the old list and show a clear status.
- **Legal data:** domain facts only; no browsing data leaves the device.

### B. Website classification

Goal: see a new adult site that is not on any list yet, without pretending that
every unknown site is safe.

- Signals: host name and URL shape (existing), page language-neutral metadata
  (title, meta description, Open Graph fields) and carefully limited visible
  text. Reading more page content needs a permission/privacy review and an
  update to the store disclosure (the current listing says page text is not read).
- Local, explainable scoring with a configurable threshold. A score is a hint,
  not proof.
- Every domain has one of three explicit states:
  **known blocked**, **classified** (with score and reason), or **unknown**.
- Unknown content is never labelled "safe". See layer E.

### C. Local AI analysis

- Keep the current ONNX image model (NudeNet 320n) locally; no cloud inference.
- Supported-page integration: images, posters, background images and CSS
  images as today. Cross-origin protected frames cannot be read; the UI must say
  so for that page.
- **Video frames:** a separate investigation. Sampling one frame every few
  seconds, cover/pause choices, cost, and the limit that some streams are not
  readable. No video claim is made until it is measured on real pages.
- Evaluation: use the v0.15 harness and the documented browser preprocessing
  reference. The M3 check showed that a Python copy of Edge's bilinear resize
  differs above 1/255 on high-frequency noise, so measurements must use the
  browser path. Model limits (drawings, unusual poses, suggestive shapes) must
  stay visible in the docs.

### D. Keyword filtering

- Keep URL keyword rules for adult words, with whole-word boundaries so
  `essex.gov.uk` and `reddit.com/r/pornfree` stay clear.
- Make keywords configurable (add/remove), with case folding and clear matching
  rules documented in the options page.
- Treat page-text keyword filtering as a future option that requires the same
  permission/disclosure review as layer B. Local processing only.
- False-positive handling: allowlist, "not blocked" feedback, and a published
  keyword list; a keyword hit can be overridden by an explicit user allow rule.

### E. Unknown-content handling

- Unknown must **not** automatically be reported as safe.
- Do **not** block every unknown domain by default: that would break the web.
- Configurable policy for uncertain results, with a safe default:
  - **Balanced (default):** scan images locally on the page. Show a neutral
    status "site not classified". Block known lists and keywords as today.
  - **Strict (opt-in):** for unknown domains, require a local scan/confirmation
    before showing risky media, and show a clear notice. Still no blanket
    blocking of all unknown sites.
  - **Open:** only known lists and detected content.
- The status popup must show which state applied, so the user is not misled.

### F. Continuous improvement

- Licensed data sources and periodic list refresh only. No unrestricted
  crawling, no collecting browsing histories, no sensitive datasets.
- Missed-domain reports: user-initiated, opt-in, sending only the domain name
  and an optional reason. No URLs of private pages, no screenshots, no browsing
  history, no automatic upload. Deduplicated and reviewed before adding.
- Signed updates and integrity checks as in layer A.
- Privacy-preserving evaluation with the aggregate-only harness; coverage and
  false-positive numbers published with method, sample size and limits.
- Measurable monitoring: list size, update success rate, rollback count,
  blocked-page complaints, allowlist requests. No per-user telemetry by default.

---

## 2. Phased roadmap (proposal only, no approval given)

| Phase | Work | Needs |
| --- | --- | --- |
| D0 | Document and test current list pipeline (dedupe, stale, rollback) | Approval |
| D1 | Signed update manifest and key pinning | Signing key, hosting |
| D2 | Additional licensed sources and false-positive queue | Licence review |
| D3 | Unknown-domain status and configurable policy UI | Privacy review |
| D4 | Local website classification from metadata/URL | Permission review |
| D5 | Optional page-text keyword filter | Permission/disclosure review |
| D6 | Missed-domain report flow and coverage metrics | Privacy review |

---

## 3. Risks and limits

| Risk | Mitigation |
| --- | --- |
| False blocks on harmless sites | Allowlist, quick rollback, review queue, whole-word rules |
| Bad or malicious update | Signature, count/shape checks, last-known-good rollback |
| False sense of safety | Explicit unknown/classified/known states; public limits |
| Privacy erosion by page reading | Permission review, local only, minimal text |
| Licence problem in a new source | Licence record per source; legal check before merge |
| Cost of hosting updates | Free static hosting with packaged fallback |
| Scope creep | Phase gates and separate approval for each phase |

This document is a plan for discussion. It does not start implementation and does
not add any detection capability or permission.
