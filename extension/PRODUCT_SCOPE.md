# Product scope — website blocking

Candidate: PornGuard AI 0.16.0 model-backed review candidate
Decision: no bundled default adult-domain database

## Explicit product decision

This candidate intentionally ships with no preloaded adult-domain database.
The absence of a bundled list is a chosen product scope, not a failed download
or an incomplete synchronization.

The exact package therefore contains:
- An empty blocklist.txt.
- An empty rules/adult.json rules array.
- The adult declarativeNetRequest ruleset disabled.
- No third-party adult-domain feeds or packaged default domain sources.

## What website blocking does

Website blocking is driven by rules the user creates:
- User-added blocked website entries.
- User-added trusted exceptions, which take precedence as described in the UI.
- User-added keyword rules in the configured matching scopes.

A new installation does not automatically block websites based on a bundled
adult-domain catalogue. Users must add the websites they choose to block.

## Separate AI feature

Supported images and sampled video frames may be checked locally when the
model runtime is available and the user has completed the required privacy
consent. AI media checks are not a default website/domain database and do not
provide comprehensive site coverage.

## Claims and limitations

Do not describe this candidate as containing a preloaded adult-site list,
blocking all known adult websites, providing comprehensive domain coverage,
or providing universal protection. Store metadata, onboarding, privacy
disclosures, screenshots and support materials must describe the same scope.

This file records product configuration and functionality only. It is not a
legal opinion, store approval, accuracy qualification, or distribution
authorization. Public distribution remains unauthorized in the package.
