---
name: capacitor-mobile-release-qa
description: Use for Capacitor Android mobile UX and Play release QA.
version: 1.0.0
metadata:
  hermes:
    tags: [capacitor, android, mobile-qa, google-play, responsive-ui]
---

# Capacitor Mobile Release QA

Use this skill for existing web applications packaged as Android apps with Capacitor, especially when mobile UX must diverge from desktop without forking business logic.

## Core workflow

1. **Inventory the real project and artifact**
   - Confirm Capacitor/core/android versions from package files instead of trusting old documentation.
   - Record package ID, `versionCode`, `versionName`, min/compile/target SDK, permissions, services, receivers, network policy, APK/AAB paths, signing state, and presence of native `.so` libraries.
   - Run the existing unit/typecheck/build baseline before editing.

2. **Separate native product behavior explicitly**
   - Detect native Capacitor execution through the Capacitor runtime API, with protocol fallback only where needed.
   - Do not equate narrow browser width with native execution.
   - Preserve desktop/web controls and behavior unless the requirement explicitly changes web.
   - In the APK, remove desktop-only components functionally rather than merely hiding them with CSS when their logic is unnecessary.

3. **Design mobile layout as constrained geometry**
   - Treat draggable labels as bounded rectangles, not free points.
   - Apply safe margins, min/max scale, snap increments, collision checks, and arena bounds before persistence.
   - Provide grid/rulers, center guides, live coordinates, undo/reset, and model-scoped replication.
   - Reject invalid layouts rather than saving visual corruption.
   - Validate extreme strings, unit changes, missing readings, large font scale, portrait/landscape, and representative widths.

4. **Model notifications as transitions**
   - Separate pure state transition classification from delivery.
   - Persist user preferences locally and validate stored JSON.
   - Notify on entering alert/critical states, not continuously while they persist.
   - Define “normal” as recovery only when transitioning from alert/critical to normal; initial normal state must be silent.
   - Use distinct Android channels for materially different severities and allow the user to disable each category.
   - Handle denied/revoked `POST_NOTIFICATIONS` without breaking monitoring.

5. **Audit Android background behavior honestly**
   - Do not promise unlimited real-time background polling with a perpetual `dataSync` foreground service.
   - Review wake locks, boot receivers, battery-optimization exemptions, foreground-service types/timeouts, and exported components.
   - If reliable alerts while the app is terminated are required, prefer server-driven push (for example FCM) and document the dependency.

6. **Prepare Google Play evidence**
   - Verify current target SDK deadlines from official Android/Play documentation.
   - Build and inspect an AAB for release; APK debug alone is not a store deliverable.
   - Keep keystores and passwords outside source control and agent transcripts.
   - Check edge-to-edge/insets, 64-bit support, and 16 KB page-size impact.
   - Produce privacy-policy draft, Data Safety inventory, permission justifications, reviewer-access instructions, content/ads/audience declarations, and closed-testing checklist.
   - Never invent legal or data-use declarations; mark owner/legal confirmations explicitly.

7. **Run release-quality QA**
   - Unit-test transitions, preference matrices, dedupe, persistence, geometry, and platform branching.
   - Visual-test mobile breakpoints and preserve a separate web regression.
   - Test clean install and upgrade, notification permission accepted/denied/revoked, offline/reconnect, process restart, and accessibility/TalkBack.
   - Inspect package/version/permissions/signature and calculate checksums from real artifacts.
   - If no physical device/emulator or Play Console is available, label those checks `INCONCLUSIVE`, never PASS.

## Quality gates

A release is not complete until:

- desktop-only controls are absent from native UI and still present on web;
- no label overlaps or leaves its arena in validated layouts;
- notification transitions match the preference matrix without duplicates;
- typecheck, lint, unit, integration, build, and visual tests have real recorded output;
- APK/AAB metadata is inspected;
- unresolved signing, physical-device, Play Console, privacy, or legal requirements are stated as blockers or reservations;
- the report emits one verdict: `APPROVED`, `APPROVED WITH RESERVATIONS`, or `DO NOT RELEASE`.

## Pitfalls

- Stale skills/docs may name an obsolete Capacitor major version or one-off build script; verify live package files first.
- CSS-only hiding can leave desktop state and effects running in the APK.
- Coordinate-only tests do not prove non-overlap; compare actual bounding rectangles at target viewports.
- A notification test that starts directly in a bad state does not prove transition dedupe.
- Debug APK success does not prove release signing, AAB validity, Play policy compliance, or production background behavior.
- Never alter the web product simply because the mobile request mentions removing “web information”; clarify or default to native-only separation.

## Session references

- See `references/tpms-capacitor-mobile.md` for the TPMS-specific architecture, paths, notification semantics, and Play findings that motivated this workflow.
