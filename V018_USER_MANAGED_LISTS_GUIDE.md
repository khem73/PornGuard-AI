# PornGuard AI v0.18 — User-Managed Lists Guide

## Bulk import

1. Open the options page.
2. Go to "Blocklist & whitelist".
3. Choose the active tab (Blocklist or Whitelist).
4. Paste domains into the text area, one per line.
5. Lines starting with # are comments.
6. Click "Preview import".
7. Review the counts.
8. Choose Merge or Replace.
9. Click "Apply import".

## Supported input

- One domain per line.
- Blank lines ignored.
- Comments start with #.
- Schemes and paths are removed before validation.
- Invalid domains are rejected.
- Public suffixes are rejected in both lists.
- Each list is limited to 200 entries.

## Export

Click "Export list" to download the current custom list as a TXT file. Only custom entries are exported.

## Diagnostics

Use "Preview diagnostic report" and "Download diagnostic report". The report contains only non-sensitive status information.