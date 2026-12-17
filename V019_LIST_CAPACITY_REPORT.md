# PornGuard AI v019 — List Capacity Report

## Source of the 200-entry cap

The 200-entry import cap matches `MAX_NAMED_DOMAINS` in `extension/rules.js`. Custom domains above 200 switch to requestDomains and lose the site name on the block page.

## Measured safe limit

200 entries keeps the named-domain path and avoids the 2 KB regex memory limit in Edge 159. The requestDomains path supports up to 1000 entries, but that path was not enabled for imports in this sprint.

## Decision

Keep the 200-entry cap for V019. It is a deliberate safe product limit. No increase is proposed without further Edge measurement.