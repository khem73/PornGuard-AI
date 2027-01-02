# PornGuard AI for Windows

A separate native Windows application built with WinUI 3 and .NET 10. It does not replace or modify the Chrome/Edge extension or Android app.

## Current implementation

- Native WinUI 3 navigation shell with adaptive Windows light/dark theme.
- Dashboard with local rule and activity counts.
- Local website block/allow rule manager.
- Exact-host and subdomain matching through the shared core evaluator.
- Website rule tester (manual test only; does not intercept traffic).
- Keyword rules with exact-phrase default, optional any-word mode and explicitly selected scopes.
- Protection preference screen with local accountability timer.
- On-device ONNX Runtime image classification using a user-imported, hash-pinned NotSoSafety Nano v0.10-preview model.
- Bicubic 256x256 letterbox preprocessing and score-shape/range validation.
- Model weights are not bundled; import verifies exact file size and SHA-256 before local installation.
- Local activity history.
- Local data reset and privacy controls.
- MSIX project structure and development package manifest.

## Browser extension rule hand-off

The Windows app can export its custom website block/allow rules and keyword rules as a validated JSON file. In the Edge/Chrome extension, open Settings backup, choose that file, preview it, and apply the import. The importer changes only those three rule lists and preserves the extension's other preferences. The extension then applies its own browser request-filtering and page-text rules.

This is an explicit file hand-off, not live synchronization. The Windows app itself still does not intercept browser requests or Windows network traffic, and it does not protect non-browser applications.

## Important limitations

This preview is a settings and rule-management application. It does not filter browser traffic, Windows network traffic or other applications. The protection toggle records a preference only. The Image check page can classify one selected image locally after the exact model artifact is imported. It does not upload the image or save its pixels. This is an owner/local engineering preview only; it does not automatically block or blur content, scan video, or protect browser tabs. The model is not bundled or publicly redistributed because training-data rights review remains open.

No app-wide or universal protection claim is made.

## Technology

- UI: WinUI 3
- Framework: .NET 10
- Windows App SDK: 2.7.2
- Package: MSIX
- Minimum Windows version declared: Windows 10 version 1809 (build 17763)
- Default app data: local Windows user profile

## Build on Windows

Install the .NET 10 SDK, Visual Studio 2026 with the WinUI application development workload, and enable Windows Developer Mode. Microsoft's WinApp CLI workflow is also supported.

From the repository root:

    dotnet restore apps/windows/src/PornGuardAI.App/PornGuardAI.App.csproj
    dotnet build apps/windows/src/PornGuardAI.App/PornGuardAI.App.csproj --configuration Release -p:Platform=x64
    dotnet test apps/windows/tests/PornGuardAI.Core.Tests/PornGuardAI.Core.Tests.csproj --configuration Release

For local interactive launch with package identity, install the WinApp CLI and run winapp run from the app project folder.

## AI model details

See [Windows AI integration status](AI_INTEGRATION_STATUS.md) for the pinned model hash, input/output contract, rights separation and remaining validation steps. The model weights are user-imported and are not bundled in the app.

## Store identity

The package manifest currently contains a development identity. Replace the Identity and publisher values with the exact values assigned by Partner Center after the app name is reserved. Do not upload the development-identity package as the final Store submission.

See PRIVACY.md and STORE_LISTING_DRAFT.md.
