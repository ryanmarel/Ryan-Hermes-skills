---
name: react-operational-dashboard-resilience
description: Use when building React NOC dashboards with SSE/admin UI.
version: 1.0.0
---

# React Operational Dashboard Resilience

## Purpose

Use this class-level workflow for React/Vite operational dashboards that combine live SSE telemetry, dense TV/NOC views, administrative CRUD modals, and browser QA against local Node services.

It complements visual-design skills by covering runtime integrity, concurrency, accessibility isolation, and safe QA process lifecycle.

## Workflow

1. Define shared runtime schemas for every REST/SSE payload; never rely on TypeScript casts after `JSON.parse`.
2. Keep operational snapshots and administrative collections separate when the snapshot filters disabled/inactive assets.
3. Implement async UI with request generations plus `AbortSignal`; test React StrictMode and out-of-order completion.
4. Reconcile SSE and confirmed mutations using an authoritative sequence/epoch captured at confirmation time.
5. Implement modal isolation as a global stack: only the top modal is active; lower modals and background are inert.
6. Test incomplete/duplicate telemetry, empty/error states, real telemetry age, focus/error association, and responsive TV/mobile layouts.
7. Run browser QA with explicit ports and a tracked process tree; teardown every resource in independent cleanup steps.
8. Verify tests, typecheck, real lint, build, screenshots, console/network, process survivors, and ports before completion.

## Non-negotiable checks

- SSE sequence survives server restart or uses an explicit stream epoch.
- EventSource disconnect removes listeners, handlers, retry timers, and stale callbacks.
- Disabled assets remain available in administrative CRUD.
- State and mirror refs update from the same confirmed value; include `save -> refresh` regression coverage.
- Field errors use `aria-invalid`, `aria-describedby`, a live summary, and focus the first invalid field.
- Only the top stacked modal is exposed to assistive technology.
- QA teardown kills only the spawned, identity-verified tree; PID reuse must never kill an external process.
- Report only cleanup properties actually proven by the platform.

## Reference

Read `references/react-noc-dashboard-qa.md` for detailed implementation patterns, race scenarios, visual thresholds, and cross-platform process teardown rules.

## Pitfalls

- `mountedRef` alone does not protect StrictMode effect replay.
- In-memory snapshot counters can freeze clients after server restart.
- Using an enabled-only SSE snapshot as an admin list makes disabled assets impossible to reactivate.
- Capturing an SSE baseline when a PUT starts can discard the confirmed override if SSE advances while awaiting.
- Per-modal scroll/inert cleanup breaks when modals close out of order; use a global reference-counted stack.
- Killing by PID alone risks PID reuse; killing by path substring risks unrelated sibling processes.
- A successful `npm run lint --if-present` is not proof that lint ran.
