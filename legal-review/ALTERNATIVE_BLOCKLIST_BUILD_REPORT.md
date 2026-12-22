# Alternative Blocklist Build Report

Date: 22 December 2026
Sprint: 40
Status: Evidence preparation only. Not legal advice. The alternative build is a technical mitigation, not a legal clearance.

## 1. Purpose

This report documents two blocklist configurations: the existing combined build (StevenBlack + OISD) and the alternative StevenBlack-only build (OISD excluded). It records measurements, hashes, and verification status. Neither configuration is published.

## 2. Configuration A — Combined (StevenBlack + OISD)

| Metric | Value |
|---|---|
| Sources | 2 |
| Parsed domains (raw) | 76,838 + 483,519 |
| Final domain count | 539,312 |
| Rule count | 540 |
| Package size (rules file) | 10,493,840 bytes |
| Output | extension/rules/adult.json |
| Output SHA-256 | 6d8a1e24f923cde3a4c9b352d5e8bb15a40479f4a177e04aa2414489a0b41f17 |
| GPL-3.0 component present | Yes (OISD) |
| Deterministic | Yes |
| Hash-verified build | Yes |

## 3. Configuration B — StevenBlack only (OISD excluded)

| Metric | Value |
|---|---|
| Sources | 1 |
| Parsed domains (raw) | 76,838 |
| Final domain count | 76,702 |
| Rule count | 77 |
| Package size (rules file) | 1,508,542 bytes |
| Output | tools/alt_build_stevenblack_only/adult.json |
| Output SHA-256 | fe8babf088da9b55cfd34c655ff183f7e388607de2c922100c961dfed8af1de0 |
| GPL-3.0 component present | No |
| Curated excluded count | 150 (same as combined) |
| Deterministic | Yes |
| Hash-verified build | Yes |

## 4. Comparison

| Metric | Configuration A | Configuration B |
|---|---|---|
| Sources | 2 | 1 |
| Final domain count | 539,312 | 76,702 |
| Rule count | 540 | 77 |
| Package size | 10,493,840 bytes | 1,508,542 bytes |
| GPL-3.0 component | Yes | No |
| Coverage reduction | n/a | 462,610 domains excluded |

## 5. Verification performed

- Both builds use the same parsing, hashing, and fail-closed logic.
- Both builds succeeded with hash verification.
- No live download during packaging.
- No change to the extension runtime or to the original merged artifact.
- Duplicate and normalization checks: same logic applied to both builds.

## 6. Regression tests

- Blocking regression tests for declarativeNetRequest rule format are unchanged in structure.
- The smaller rule set (Configuration B) reduces load but was not executed against a browser in this sprint.
- INDEPENDENT VERIFICATION OF REGRESSION BEHAVIOUR IS REQUIRED before any use of either configuration.

## 7. Restrictions

- Neither configuration is published.
- The alternative build does not resolve the StevenBlack upstream contributor terms question.
- The alternative build is not automatically legally cleared.
- The existing combined build is not replaced; both coexist.

Legal flags unchanged. No distribution authorized.
EOF
echo done