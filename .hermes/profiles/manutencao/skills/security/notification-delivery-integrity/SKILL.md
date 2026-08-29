---
name: notification-delivery-integrity
description: Use for anti-flood notifications with truthful evidence.
---

# Notification Delivery Integrity

Use this skill when a service sends Telegram, email, SMS, webhooks, or similar external notifications and must remain correct across concurrency, retries, persistence faults, configuration changes, and restarts.

## Core invariants

1. **Transport outcome and bookkeeping outcome are different facts.**
   - Only a transport failure may create a delivery `FAILED` result.
   - A confirmed transport success followed by a database failure is `UNKNOWN` or `DELIVERED_BOOKKEEPING_DEGRADED`, never `FAILED`.
   - Never automatically resend after confirmed transport success merely because persistence failed.

2. **Reserve before sending, finalize after sending.**
   - Acquire the anti-flood reservation atomically with `BEGIN IMMEDIATE` or an equivalent serialized write.
   - Revalidate the reservation/configuration identity immediately before transport.
   - On successful finalization, persist delivery result, global evidence, cooldown, and release in one transaction.

3. **Uncertain outcomes are finite, visible, and recoverable.**
   - Use a finite quarantine of at least `max(cooldown, recovery_quarantine)`.
   - Persist an authoritative `UNKNOWN` record with configuration revision, dedupe key, public diagnostic code, quarantine deadline, and reconciliation state.
   - Configuration revision changes invalidate old reservations.
   - Startup and cycle reconciliation may expire quarantine or rebuild projections, but must never invent `SUCCESS` or `FAILED`.

4. **Operational evidence needs a total order.**
   - Use a shared monotonic ID across explicit tests and actual deliveries.
   - Do not order independent tables by millisecond timestamp plus source priority.
   - Legacy timestamp ties with conflicting results must surface as ambiguous (`NOT_VERIFIED` or conservative degradation), not an arbitrarily selected result.

5. **Configuration evidence is revision-scoped.**
   - Increment revision atomically on real configuration changes.
   - An old success must not certify a new token/chat/endpoint.
   - `SUPPRESSED` by policy or cooldown is not a transport failure and must not degrade transport health.

## Authoritative record and projections

Keep the durable delivery/outbox row as the source of truth. Audit or incident tables are projections.

- Store every field needed to reconstruct the projection in the authoritative row.
- Projection failure must not roll back the authoritative outcome.
- Emit a sanitized public diagnostic such as `INCIDENT_PROJECTION_DEGRADED`.
- Reconcile every authoritative `UNKNOWN` row whose projection is absent or stale.
- Determine staleness with one centralized, NULL-safe comparison used by selection, upsert, projected-state marking, and pending counts.
- Upsert all derived fields, not only status and revision.
- Health decisions must read the authoritative source, never depend solely on a reconstructible projection.

## Health semantics

Recommended states:

- `DISABLED`: notification channel intentionally disabled.
- `NOT_VERIFIED`: current configuration revision has no ordered real evidence, or legacy evidence is ambiguous.
- `UP`: latest ordered evidence for the current revision is confirmed success and no active authoritative uncertainty remains.
- `DEGRADED`: latest ordered evidence failed, an active `UNKNOWN` quarantine exists, or an incident projection remains pending/degraded.

A later success for another dedupe key must not hide an active authoritative uncertainty unless the product explicitly defines that scope.

## Fault-injection matrix

Write tests before implementation and inject failure at each boundary:

- reservation acquisition;
- transport before/after response;
- success delivery insert;
- global evidence insert;
- cooldown update;
- reservation release;
- authoritative UNKNOWN insert;
- incident projection insert/upsert;
- reconciliation under two connections;
- restart with persistent projection failure;
- configuration revision change during an in-flight send.

For confirmed transport success plus each post-send fault, assert:

- transport called exactly once;
- no false `FAILED` evidence;
- finite dedupe quarantine blocks immediate duplicate;
- health/logs expose sanitized degradation;
- authoritative audit survives restart;
- repair creates exactly one projection after the fault is removed.

## Migration discipline

- Never edit an applied migration; add a new repair migration.
- Run migration discovery and application under a serialized transaction.
- Test idempotence, reopen, two connections/processes, and source/dist byte equivalence.
- Backfills must not invent ordering or expiry. Recover deadlines from an unambiguous reservation; otherwise persist an explicit ambiguous state.

## Security and logging

- Never log token, chat ID, request body, URL query, stack, or filesystem path by default.
- Use an allowlist for operational metadata (`requestId`, phase, entity IDs, public code, revision).
- Public errors should state whether transport is confirmed, failed, or uncertain without exposing provider payloads.

## Verification checklist

- [ ] No mutation is automatically retried after an externally confirmed outcome.
- [ ] Reservation/config update is serialized across connections.
- [ ] Quarantine is finite and revision-aware.
- [ ] Evidence has a shared monotonic order.
- [ ] `SUPPRESSED` is excluded from transport health.
- [ ] Health reads authoritative records.
- [ ] Projection reconciliation is NULL-safe and integral.
- [ ] Fault injection proves transport-at-most-once after success.
- [ ] Migrations pass reopen/concurrency/dist checks.
- [ ] No real external notification occurs in automated tests.

See `references/tpms-telegram-evidence-hardening.md` for a condensed worked example and regression matrix.
