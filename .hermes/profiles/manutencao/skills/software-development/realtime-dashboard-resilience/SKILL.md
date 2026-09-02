---
name: realtime-dashboard-resilience
description: Use when building realtime dashboards with SSE and SQLite.
---

# Realtime Dashboard Resilience

Build local realtime operational dashboards so correctness survives concurrency, restarts, malformed events, slow clients, clean installs, and development-process teardown.

## Trigger

Use for React/Vite + Node/SQLite dashboards that combine telemetry cycles, SSE, persistent events, notification side effects, or local WSL/Windows operation.

## Core workflow

1. Define shared runtime schemas for every wire payload. TypeScript casts are not validation.
2. Write RED tests for malformed JSON, structurally invalid objects, stale sources, duplicate/out-of-order messages, restart, and multi-connection concurrency.
3. Keep telemetry classification in the backend. Frontends display already-classified state.
4. Persist state changes and transition events atomically in one short SQLite transaction.
5. Perform Telegram or other network I/O only after commit. Never hold a SQLite transaction across an `await`.
6. Fence recurring work with an atomic, expiring lease. Renew and verify ownership before and after long external operations.
7. Make snapshot ordering survive server restarts: persist a globally monotonic sequence or include a stream epoch. Never rely only on an in-memory counter.
8. In the client, accept events only from the active EventSource, reject stale sequence values within an epoch, and fully disconnect old sources.
9. Verify clean-clone build/dev flows. Shared workspaces must build before consumers and have one watcher, not duplicated watchers.
10. Run browser QA at required breakpoints, then prove test servers, ports, process trees, timers, and temporary clones are gone.

## SQLite rules

- Use WAL plus a bounded busy timeout when multiple connections participate.
- Acquire write ownership before decision reads when a decision must be atomic (`BEGIN IMMEDIATE` or one atomic statement).
- Use owner tokens in leases and releases so a stale worker cannot release a successor's lease.
- Renew leases during batches whose cumulative external timeout can exceed the TTL.
- On event-persistence failure, roll back the associated status update so the next cycle can retry.
- Paginated `COUNT` and `SELECT` must share one read snapshot.
- Filters for “latest delivery” must filter the same latest row that is projected.
- Bound JavaScript-facing integer counters to `Number.MAX_SAFE_INTEGER` and fail explicitly at the boundary.

## SSE client lifecycle

A disconnect operation must be idempotent and must:

- remove named event listeners;
- clear `onopen` and `onerror`;
- cancel retry timers;
- close the EventSource;
- clear the active-source reference.

Every callback must verify that its source is still active and the hook is not stopped. Validate both snapshot and operational events with strict shared schemas. An invalid `STOPPING` event must never terminate reconnection.

## SSE server lifecycle

- Serialize the initial frame before adding the client to the registry.
- Send explicit event names, IDs, and retry guidance.
- Bound backpressure with drain handling and timeout.
- Remove drain listeners and timers on drain, timeout, close, serialization failure, and shutdown.
- Make shutdown idempotent: stop new ticks, await in-flight work, close SSE clients/server, then close SQLite.

## Clean runtime verification

Development smoke tests must use a temporary clean clone, explicit strict ports, readiness probes, and `try/finally` cleanup. Terminate the entire process tree, not only the npm/shell wrapper:

- Windows: `taskkill /PID <pid> /T /F` for the PID created by the test.
- POSIX: start a detached process group, send `SIGTERM` to the group, wait, then use `SIGKILL` only as fallback.

After teardown, verify all of the following:

- child process emitted `close`/`exit`;
- selected ports are no longer listening;
- no Node/npm/Vite process references the temporary clone;
- the temporary clone was removed;
- unrelated processes were never selected by name or global port scans for termination.

## Visual and accessibility gate

For monitoring dashboards, prioritize compact hierarchy, high contrast, tabular numerals, explicit status text, and operational density over decorative cards. Verify desktop TV, laptop, tablet, and mobile. Status must not rely on color alone. Use semantic controls, visible focus, minimum 24×24 CSS-pixel targets, complete accessible names, and `prefers-reduced-motion`.

## Verification checklist

- [ ] RED observed for each new behavior.
- [ ] Runtime schemas reject malformed and extra-field payloads.
- [ ] Two SQLite connections prove atomic behavior where relevant.
- [ ] Restart/reopen tests prove ordering continuity.
- [ ] No DB lock spans external I/O.
- [ ] Retry/unmount/StrictMode tests prove source cleanup.
- [ ] Clean clone builds without residual `dist` artifacts.
- [ ] Real dev smoke leaves zero listeners/processes/clones.
- [ ] Build, typecheck, real lint, tests, migration packaging, and diff checks pass.
- [ ] Browser screenshots were inspected, not merely generated.

## Reference

See `references/field-lessons.md` for failure patterns and regression-test shapes distilled from an implementation session.
