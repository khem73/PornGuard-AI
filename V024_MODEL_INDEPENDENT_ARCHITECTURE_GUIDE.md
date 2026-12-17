# PornGuard AI V024 — Model-Independent Architecture Guide

Date: 17 December 2026
Status: BEGINNER GUIDE.

## 1. Why policy.js was coupled to NudeNet

policy.js previously contained EXPLICIT_CLASSES/SUGGESTIVE_CLASSES (NudeNet label names) and scoreVerdict, which interpreted NudeNet labels. This tied shared policy to one model.

## 2. What a model adapter does

Loads model, preprocesses, runs inference, interprets output into normalized evidence, disposes. Thresholds stay in policy.

## 3. What normalized evidence means

A common shape (provider, status, category, score, regions, ...) that any model can produce. Shared policy consumes only this, not native labels.

## 4. Classifiers vs detectors

Classifier: whole-image probabilities. Detector: boxes + class scores. Scores are not directly comparable across types.

## 5. Shared policy

verdictFromScores, validateFreshResult, rememberedVerdict operate on explicit/suggestive scores. No model labels.

## 6. Why scores cannot always be compared

Different models, calibrations, and output types. Do not force a common probability.

## 7. Why UNKNOWN and ERROR matter

Invalid/missing output is never safe. Fail closed.

## 8. Mock provider

tools/v022_mock_provider.mjs tests the contract through real policy.js validation.

## 9. Connecting future models

New adapter + ai_config entry + offscreen import. No changes to content.js/background.js/policy.js.

## 10. Licensing blockers

All candidates remain BLOCKED. No integration until cleared.
