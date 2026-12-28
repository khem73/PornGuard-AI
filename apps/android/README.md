# PornGuard AI Android Application

Planned native client: Kotlin + Jetpack Compose, local persistence, and an Android-specific AI provider adapter. This directory is an architecture boundary only; it is not yet an Android Studio/Gradle project.

## V1 scope

- Native onboarding, dashboard, settings and local activity history.
- Image scanner using media explicitly selected through Android's system photo picker or Storage Access Framework.
- On-device inference only, with distinct unavailable, error, uncertain, flagged and safe states.
- User-managed host and keyword preferences; these do not block traffic from other apps in V1.

## Explicitly out of scope

- Device-wide monitoring or claims of protection inside every Android app.
- AccessibilityService monitoring or VPN filtering. These require separate product, security, consent and Google Play policy reviews.
- Image uploads, cloud moderation, accounts, analytics, telemetry or cloud sync by default.

## Shared contracts

Implement Kotlin data classes and validators conforming to `packages/protection-core`. Keep Android storage, lifecycle, media picker and ONNX Runtime Android behind platform adapters. Inference failure must never become a safe verdict.

## Build setup

Gradle wrapper, Android Gradle Plugin, Kotlin, Compose BOM, SDK levels and reproducible build instructions will be pinned when the native Gradle scaffold is introduced. Do not copy unverified versions from an old template.
