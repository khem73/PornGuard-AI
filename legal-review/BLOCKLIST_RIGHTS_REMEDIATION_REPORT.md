# Blocklist Rights Remediation Report

Date: 22 December 2026
Sprint: 42
Status: Unresolved. No distribution authorized.

## 1. Reviewer decisions

- OISD GPL-3.0: NOT RECEIVED.
- StevenBlack MIT: NOT RECEIVED.
- Combined blocklist: NOT RECEIVED.
- OISD-excluded alternative: NOT RECEIVED.

## 2. Combined build (Configuration A)

- Status: PRESERVED (not deleted, not replaced).
- Artifact: extension/rules/adult.json, SHA-256 6d8a1e24f923cde3a4c9b352d5e8bb15a40479f4a177e04aa2414489a0b41f17, 539,312 domains, 540 rules.
- GPL-3.0 component (OISD) present: yes.
- No change made.

## 3. OISD-excluded alternative (Configuration B)

- Status: EXISTS (Sprint 40), NOT APPROVED for distribution.
- Artifact: tools/alt_build_stevenblack_only/adult.json, SHA-256 fe8babf088da9b55cfd34c655ff183f7e388607de2c922100c961dfed8af1de0, 76,702 domains, 77 rules.
- No GPL-3.0 component.
- Still subject to StevenBlack upstream contributor terms review (LB-04).
- Not treated as legally approved without its own review.

## 4. Technical remediation performed

- None. No rebuild, no hash regeneration, no package inventory update.
- Reason: no reviewer decision or owner approval to change the active blocklist.

## 5. Remediation available if approved

- If combined build cannot be cleared: use Configuration B after owner approval.
- Verify source provenance, rebuild, rerun domain and blocking regression tests, generate new hashes and package inventories.
- If Configuration B cannot be cleared: prepare a clean-room blocklist or remove blocklist feature.

## 6. Status

- LB-03: INDEPENDENT LEGAL REVIEW PENDING.
- LB-04: RIGHTS-HOLDER CONFIRMATION PENDING.
- Blocklist rights: NOT RESOLVED.
EOF
echo done