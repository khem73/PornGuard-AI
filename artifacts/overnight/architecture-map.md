# Architecture Map

## Content script
- Consent gating, workload persistence, cleanup, scanning, observers, listeners.

## Background script
- Consent generation counter, classification, warmup, memory, activity, rules.

## Messaging
- content -> background: classifyUrl, classifyDataUrl, warmUp, activityEvent, rememberMedia, cachedVerdicts, engineStatus.
- background -> content: verdicts, status.

## Storage
- chrome.storage.local: settings, onboarding, pageWorkload, activity, memory, cached verdicts.

## DNR
- Static adult ruleset and dynamic rules managed by background.

## Tests
- onboarding_test.mjs, consent_integrity_test.mjs, consent_lifecycle_test.mjs, browser acceptance tests.