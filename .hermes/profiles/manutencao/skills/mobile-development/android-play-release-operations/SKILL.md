---
name: android-play-release-operations
description: "Use when preparing an Android app for Google Play release."
metadata:
  scope: class-level
  platform: android
  workflow: release-and-play-console
---

# Android Play Release Operations

Use this skill when an Android/Capacitor app must move from QA to Google Play. The goal is a verified, reproducible release artifact and an honest handoff of the remaining Play Console work—not merely a successful Gradle build.

## Non-negotiable safety

- Never request, type, retain, or report keystore passwords, private keys, API tokens, or server credentials.
- Never call an unsigned, debug-signed, or locally unverified bundle "ready for Play".
- Preserve the source tree and keep signing material outside the repository/project staging tree.
- Do not publish or activate a Play release automatically unless the user explicitly requests that external action and all prerequisites are verified.
- Treat Play Console approval, identity verification, policy review, and account-specific testing requirements as external outcomes that cannot be inferred from a local build.

## Verified workflow

1. **Audit before editing**
   - Confirm `applicationId`, `versionCode`, `versionName`, `minSdk`, `compileSdk`, and `targetSdk`.
   - Inspect the release checklist, privacy policy, Data Safety inventory, manifest, merged manifest, and build outputs.
   - Check whether a release keystore is available without exposing secret values.
   - Record baseline QA evidence: unit/type/lint/build tests, physical-device smoke, crash/ANR logs, and web regression.

2. **Separate source, staging, and signing**
   - Keep the authoritative source in its existing location.
   - If Android Studio on Windows cannot write to a WSL/UNC project, do not weaken permissions blindly. Create a Windows staging copy for IDE-only operations and keep the WSL source authoritative.
   - If the staging copy references Capacitor modules through relative `../../node_modules` paths, mirror the required modules at the path implied by that relative reference and re-run Gradle sync.
   - Use JDK 21 when the project compiles Java 21.

3. **Generate and verify the bundle**
   - Build the web assets, run Capacitor sync, and run `bundleRelease`.
   - Use Android Studio's `Build > Generate Signed App Bundle or APK > Android App Bundle` when the user is creating the upload keystore.
   - For a first Play upload, the local key is an upload key; Google Play App Signing can hold the app-signing key.
   - Verify the exact AAB path, size, SHA-256, package/version metadata, and signature. `jarsigner -verify -verbose -certs` must report `jar verified`; an unsigned result is a hard blocker.
   - A self-signed upload certificate can be valid for this purpose; a public CA chain is not required for the upload keystore.

4. **Validate the release on device**
   - Install the matching APK on a real Android device, verify the package/version, open the app, exercise the critical flow, and inspect logcat for fatal exceptions and ANRs.
   - Validate mobile-only behavior separately from web regression. Ensure desktop controls removed from APK remain available on web.
   - If the app uses local alerts, document whether alerts work only while the app is active; do not promise killed-process delivery without server-side push.

5. **Prepare Play Console compliance**
   - Publish a privacy policy at a public HTTPS URL requiring no login. A local Markdown file does not satisfy this requirement.
   - Verify the URL itself returns `200` and contains the approved controller/contact, retention, sharing, legal basis, deletion/request process, and actual data practices.
   - Complete Data Safety from confirmed backend and legal facts, not from frontend assumptions.
   - Prepare store listing assets, screenshots without sensitive data, content rating, target audience, ads declaration, support contact, reviewer access, and countries/category.
   - For personal developer accounts, check Play Console for identity verification and any account-specific closed-testing requirement; do not assume a CNPJ is required.

6. **Handoff honestly**
   - Report exact artifact paths, hashes, signature status, test evidence, and blockers.
   - Distinguish: local build complete; upload-ready bundle complete; Play Console submission complete; Google review approved. These are different states.

## Common pitfalls and fixes

- **Android Studio says the project has restricted write permissions:** use a Windows staging copy rather than repeatedly importing the WSL UNC path.
- **`Failed to resolve: project :capacitor-android` or `:capacitor-local-notifications`:** inspect `capacitor.settings.gradle`; copy the required Capacitor packages to the filesystem location resolved by its relative paths, then sync again.
- **Menu/signing flow is disabled:** finish Gradle sync, use the Android project root, select the `app` module, and ensure the correct JDK is configured.
- **The AAB exists but is unsigned:** stop; configure the local upload keystore and rebuild. Do not upload it.
- **The domain works for API traffic but privacy URL returns 404:** the backend may intentionally expose only `/api/*`. Publish a dedicated static policy route/page and verify it publicly before using it in Play Console.
- **Many `Download ... took ... ms` lines:** these are successful dependency downloads. Only `Gradle sync failed`, `BUILD FAILED`, or a red error is a failure.

## Supporting detail

See `references/wsl-capacitor-play-release.md` for the validated WSL/Windows staging workaround, signature verification commands, and Play handoff checklist.
