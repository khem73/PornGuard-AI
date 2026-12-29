# PornGuard AI Android Application

Native Android client built with Kotlin and Jetpack Compose.

## Current development slice

- Native onboarding and bottom navigation for Home, Scan, Activity and Settings.
- System image picker for explicitly selected local images.
- Local DataStore persistence for onboarding completion and sensitivity preference.
- Explicit scan states: not started, unavailable, error, uncertain, flagged and safe.
- AI is intentionally unavailable in this build; selecting an image does not classify it.
- No network permission, image upload, analytics, telemetry, account or sync.
- Website and keyword rules are not yet implemented and will not block other apps.

## Build

Open this directory in Android Studio, or use Gradle 9.5.0 with JDK 17:

    gradle -p apps/android :app:testDebugUnitTest
    gradle -p apps/android :app:lintDebug
    gradle -p apps/android :app:assembleDebug

SDK requirements: Android SDK Platform 37 and Build Tools 36.0.0. This project does not yet include the binary Gradle wrapper. The build has not been executed in the current development environment.
