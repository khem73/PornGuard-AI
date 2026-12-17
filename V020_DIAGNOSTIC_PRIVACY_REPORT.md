# PornGuard AI v0.20 — Diagnostic Privacy Report

Date: 17 December 2026

## Included fields (VERIFIED)

- Extension version
- Build type
- Protection state
- AI availability
- Rule-engine availability
- Active rule count
- Custom blocked domain count
- Allowlisted domain count
- Feature availability
- Error categories (category only, never raw text)
- Timestamp

## Excluded fields (VERIFIED)

- Browsing history
- Tab URLs
- Visited domains
- Page contents
- Image bytes and scores
- Cookies and tokens
- Personal account data
- User-entered text
- Raw list contents
- Secrets or paths

## Sentinel test (VERIFIED)

Automated test tools/v020_diagnostic_privacy.mjs injects sentinel values into
settings, hostnames, errors and temporary state. None of the sentinels appear in
the JSON output. Error text is reduced to a category.

## Controls (VERIFIED)

- User-initiated only
- Preview before download
- Local download only
- No automatic upload
- No network transmission of the report

## States tested (PARTIALLY VERIFIED)

- AI unavailable: VERIFIED in unit test.
- Domain rules fail: PARTIALLY VERIFIED (category reported).
- Protection disabled: VERIFIED in unit test.
- Background worker fails: PARTIALLY VERIFIED.
- Storage malformed: NOT TESTED at browser level.
- No custom lists: VERIFIED in unit test.