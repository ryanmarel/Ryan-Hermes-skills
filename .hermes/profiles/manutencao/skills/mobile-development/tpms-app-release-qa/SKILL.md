---
name: tpms-app-release-qa
description: "Use for TPMS Android evolution and release QA."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  domain: mobile-development
  project: TPMS Linha Amarela
  platform: Android/Capacitor
  hermes:
    tags: [tpms, android, capacitor, qa, adb, play-console]
    related_skills: [tpms-android-capacitor]
---

# TPMS App Release QA

## When to Use

Use for every TPMS Android feature change, UI evolution, APK/AAB build, physical-device test, or Google Play release.

Use this skill whenever the TPMS Android app is changed, rebuilt, released, or prepared for Google Play. Treat every non-trivial evolution as an artifact that must be implemented, tested, documented, and verified before declaring it complete.

## Invariants

- Preserve the web dashboard unless the request explicitly changes web behavior.
- Native-only controls and layout changes must be gated by Capacitor/native detection.
- Never invent test data, release status, package identifiers, signatures, or Play Console results.
- Never request, type, expose, or store passwords, tokens, private keys, or keystore secrets in chat.
- Do not claim a signed AAB until signature verification succeeds.
- Do not claim physical QA until the device is actually detected and tested through ADB.
- Keep backups outside the project before editing source or Android files.
- Do not publish to production automatically; internal/closed testing must be distinguished from production.

## Standard evolution workflow

1. Inspect current source, Android manifest, Capacitor config, version, tests, and deployment state.
2. Load relevant specialized skills before acting, especially Capacitor, browser QA, accessibility, security, and testing skills.
3. Define acceptance criteria and identify whether the change is native-only, web-only, or shared.
4. Create a timestamped backup before editing.
5. Add or update tests first when the behavior is testable.
6. Implement the smallest change satisfying the acceptance criteria.
7. Run separately:
   - TypeScript typecheck;
   - ESLint;
   - targeted unit tests;
   - full relevant unit suite;
   - web build;
   - Playwright/E2E tests;
   - Capacitor sync;
   - Android debug/release build as applicable.
8. Validate visual behavior at relevant mobile and desktop widths. Do not use desktop screenshots as mobile Play Store screenshots.
9. For physical QA, use Windows ADB when USB is attached through Windows. Confirm the device is `device`, not `unauthorized` or missing.
10. Install the APK with ADB, launch the exact package, collect a screenshot, inspect the UI, and scan logcat for `FATAL EXCEPTION` and ANR.
11. Exercise the changed behavior physically, including native-only controls, gesture refresh, settings access, notification permission, and modal layout when relevant.
12. Verify final artifact metadata: application ID/package, versionCode/versionName, target/compile SDK, merged-manifest permissions, artifact existence and size, APK signature with `apksigner`, and AAB signature with `jarsigner` or equivalent.
13. Keep unsigned inspection bundles explicitly named `UNASSIGNED`; never confuse them with upload-ready artifacts.
14. For Play Console preparation, verify the public privacy URL with an actual HTTPS request, inspect Data Safety against real backend behavior, and distinguish internal, closed, and production tracks.
15. Record verified results, known limitations, pre-existing failures, artifact paths, and hashes in a QA report.
16. Before completion, re-check acceptance criteria and update this skill if a new reusable procedure or pitfall was discovered.

## ADB procedures

Use the Windows ADB executable when USB is attached to Windows, with the configured server port if needed:

```bash
export ADB_SERVER_PORT=5038
adb="$LOCALAPPDATA/Android/platform-tools/adb.exe"
"$adb" devices -l
"$adb" install -r "C:/path/to/app-debug.apk"
"$adb" logcat -c
"$adb" shell monkey -p com.tropos.tpms 1
"$adb" logcat -d -v brief | grep -E 'FATAL EXCEPTION|ANR in com\\.tropos\\.tpms'
```

If the device is `unauthorized`, the user must accept the RSA dialog on the phone. If no device appears, check a data-capable USB cable, MTP mode, USB debugging, the Windows driver, and the correct ADB server.

Do not uninstall a Play-installed package merely to install a differently signed debug APK without explicit user approval; use a matching signing key or request confirmation first.

## Play Store gates

- New package IDs must be chosen before the app is created in Play Console; package names are unique and effectively permanent.
- A personal developer account may publish without a CNPJ, but identity verification and account-specific testing requirements still apply.
- A new personal account may require a closed test with at least 12 opted-in testers continuously for 14 days before production access.
- Internal testing can be used with fewer testers but does not by itself grant production access.
- Privacy policy must be public, HTTPS, applicable to the app, and free of placeholders.
- Data Safety declarations must be based on actual app and backend behavior, not assumptions.
- Production requires complete store listing, content rating, target audience, ads declaration, Data Safety, privacy policy, review access instructions, screenshots, and a verified signed AAB.

## Play Store asset rules

- App icon: PNG, 512x512, under the Play limit, neutral and free of corporate branding unless explicitly approved.
- Feature graphic: PNG/JPEG, 1024x500, under 15 MB, no personal or operational data.
- Phone screenshots: 2–8 files, PNG/JPEG, generally 9:16 or 16:9, each side within Play limits, captured from the native APK when the listing describes native behavior.
- Never upload screenshots containing external phone overlays, private notifications, passwords, tokens, or misleading web-only controls.

## Reporting format

Report in Portuguese with:

- status and honest verdict;
- files changed and backups;
- tests executed with real results;
- physical device/package evidence;
- artifact paths and hashes;
- known limitations and pre-existing failures;
- exact manual Play Console actions remaining.

When a new evolution is completed, add the reusable procedure or pitfall to this skill rather than leaving it only in the conversation.