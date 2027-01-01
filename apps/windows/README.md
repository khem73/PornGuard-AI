# PornGuard AI for Windows — development foundation

This is a separate Windows product surface. It does not replace, rebuild, or modify
the Chrome/Edge extension or Android app.

## Store distribution target

- Native UI: WinUI 3 with the Windows App SDK.
- Runtime: .NET 10 LTS.
- Package format: MSIX for Microsoft Store submission.
- Store submission is deliberately out of scope for this development branch.
  No package is signed, uploaded, reserved, or submitted here.

Microsoft recommends MSIX for new WinUI 3 Store applications. The Store re-signs
an accepted MSIX package and manages Store delivery and updates. See the Microsoft
Learn distribution and readiness documentation linked below.

## Product scope

The planned Windows V1 has a local dashboard, first-run setup, user-managed
blocked/allowed websites, user-defined keywords, protection preferences,
a user-selected local image scanner, a local activity view, and clear runtime
status.

The app must tell users exactly what each feature can and cannot affect.
A saved website or keyword list is configuration only until a separately
reviewed and tested browser integration is connected. This app does not claim
to filter all browsers, all network traffic, or other Windows applications.

## False-positive safeguards

This core library establishes rules that every future UI and integration must use:

1. Website entries match the exact hostname or a dot-delimited subdomain.
   Lookalike suffixes such as `example.com.attacker.test` never match
   `example.com`.
2. An explicit user allow entry overrides a matching block entry.
3. Custom keywords use exact-phrase matching by default. Any-word matching is
   opt-in and must be visible to the user.
4. Keywords are only evaluated in scopes selected by the user. Visible-page-text
   checks are not enabled implicitly.
5. A media signal can request treatment of that media item only. No image
   classification signal is allowed to block the entire page.
6. Uncertain and unavailable are distinct states; neither is described as safe
   and neither causes an automatic block.

No AI model is bundled in this foundation. The previously used model's
training-data and redistribution clearance remains unresolved. The scanner must
show AI as unavailable until a separately cleared model is verified.

## Privacy

Website rules, keyword rules, preferences and future activity history are stored
locally. This foundation introduces no account, telemetry, analytics, remote
moderation or image-upload path.

## Build and test

From the repository root on Windows with the .NET 10 SDK:

```powershell
dotnet test apps/windows/tests/PornGuardAI.Core.Tests/PornGuardAI.Core.Tests.csproj --configuration Release
```

The GitHub Actions workflow `.github/workflows/windows-validation.yml` runs the
same tests on a clean Windows runner.

## Next milestones

1. WinUI 3 dashboard, onboarding, navigation and cat-out brand assets.
2. Local rule/preferences persistence and website/keyword manager UI.
3. User-selected image picker with honest AI-unavailable/error states.
4. Activity/history, accessibility, responsive layout and visual QA.
5. MSIX packaging, Windows App Certification Kit, clean-machine tests,
   privacy policy, Store assets, age-rating questionnaire and review.

## Microsoft documentation

- [Choose a Windows app distribution path](https://learn.microsoft.com/windows/apps/package-and-deploy/choose-distribution-path)
- [Microsoft Store readiness checklist for MSIX apps](https://learn.microsoft.com/windows/apps/publish/store-readiness-checklist)
- [Publish your first Windows app](https://learn.microsoft.com/windows/apps/package-and-deploy/publish-first-app)
