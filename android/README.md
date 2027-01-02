# PornGuard AI — Android V1 development

This is a separate native Android project under `android/`. It does not replace or modify the browser extension build.

## Current slice

- Kotlin + Jetpack Compose app shell with Home, Scan, Protection and Activity destinations.
- Android system image picker using the Storage Access Framework via `GetContent`.
- Explicit AI-unavailable state. The current scanner is a file-selection prototype, not an AI classifier.
- No image upload, analytics, telemetry, AccessibilityService, VPN service or background screen monitoring.

## Build prerequisites

- JDK 17
- Android SDK Platform 35
- Android Gradle Plugin 8.8.1-compatible Gradle 8.10.2 or newer wrapper
- Android Studio is recommended for SDK setup and emulator/device testing.

The repository currently does not include a Gradle wrapper. From this directory, after installing a compatible Gradle distribution, run:

```sh
gradle testDebugUnitTest
gradle lintDebug
gradle assembleDebug
```

These commands have not yet been run in this development environment.

## Known limitations

The selected image URI is held only in the current UI state. No image bytes are decoded, persisted or sent anywhere. There is no inference model. User-managed rules, durable settings, scan history and onboarding are not implemented yet.

The app's website and keyword list concept, when implemented, must be scoped to explicitly supported in-app behaviour and must not imply system-wide filtering.
