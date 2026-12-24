# PornGuard AI V037 — Final GO / NO-GO Report

Updated: 24 December 2026 after PR #6 and PR #7 were merged.

## Gate results

| Gate | Decision |
|---|---|
| Reproducible public package | PASS — CI generated and verified a 47-member public ZIP |
| Artifact security | PASS — ZIP validator and negative archive tests passed |
| Edge regression | PASS — prior V036 suites remain valid on identical extension code |
| Website acceptance | PASS — clean GitHub Actions Edge run 51569502766 |
| Blocklist source fingerprinting | PASS — build-time hashes and counts are generated and validated |
| Privacy disclosure accuracy | PASS — model-free privacy policy tests passed |
| Support URL | SET — public project issue tracker |
| Privacy policy URL | SET — public repository policy page |
| Third-party redistribution rights | NO-GO — source attribution and license conditions remain unresolved |
| Microsoft policy compatibility | UNCERTAIN — external clarification has not been received |
| Publisher identity/contact | OWNER INPUT REQUIRED |
| Production submission | NO-GO |

## Technical changes merged

- PR #6: pins one upstream list source to an immutable revision and records SHA-256, byte count and parsed-domain count for each downloaded source.
- PR #7: corrects model-free privacy disclosures, retires stale model-backed store copy and obsolete remote-update instructions, sets public support/privacy URLs, adds regression tests, and runs the Website Manager acceptance suite in a clean Edge CI environment.

Merged commits:
- PR #6: `506b775381fa0db186d6743037c0ba07d7b5514b`
- PR #7: `06e166d564e4a2b0dc89b37ee0bc4922c859a8f1`

## Remaining release blockers

1. **Third-party rights are not established.** The generated package contains data from two external sources. One source now has a pinned revision, but the generator discards its embedded upstream attribution comments when producing the rules. The other source is mutable; its build-time hash is recorded, but its exact upstream revision and redistribution permission are not established. The bundled license text must not be treated as proof of permission without matching upstream evidence.
2. **Microsoft policy clarification is outstanding.** Internal review cannot guarantee that the store will accept the product's stated purpose. A response from Partner Center is still required.
3. **Publisher identity and contact details are missing.** These must exactly match the actual publisher account. They have not been guessed or invented.
4. **Owner submission approval remains outstanding.** The exact package, listing and publisher details must be reviewed in Partner Center before submission.
5. **The public beta is model-free.** Image/video AI inference is not included. The model-backed route remains blocked by unresolved model rights; this report does not authorize its redistribution.

## Decision

**NO-GO for public store submission at this time.** Technical acceptance and package validation now pass, but legal rights, external policy clarification and publisher-account details are not closed. No store submission or public release has been made.
