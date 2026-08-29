---
name: iot-telemetry-dashboard-backends
description: Use for reliable IoT telemetry dashboard backends.
version: 1.0.0
platforms: [windows, linux]
metadata:
  hermes:
    tags: [iot, telemetry, dashboards, sqlite, notifications, security, sse]
    related_skills: [backend-patterns, security-review-webapp, frontend-browser-qa]
---

# IoT Telemetry Dashboard Backends

## Purpose

Use this skill when building or reviewing a local or edge-hosted backend that ingests telemetry, classifies readings, records state transitions, streams snapshots to a dashboard, and triggers external notifications.

The operating priorities are:

1. one authoritative classification path in the backend;
2. durable and internally consistent event history;
3. no duplicate external notifications under concurrency;
4. no secret leakage through API responses or logging extensions;
5. deterministic tests for time, randomness, races, and database snapshots;
6. failure isolation without silent data loss.

## Architecture boundaries

Keep these units separate:

- **Telemetry adapter:** converts real or mock input into canonical readings.
- **Domain classifier:** pure functions for thresholds, units, and status.
- **Transition service:** compares old/new domain state and creates events.
- **Persistence layer:** owns short SQLite transactions and migrations.
- **Notification service:** performs external side effects only after durable state commits.
- **Snapshot publisher:** emits already-classified data through SSE/WebSocket/polling.
- **Dashboard frontend:** renders statuses but never reimplements threshold rules.

Use dependency injection for clock, random source, HTTP transport, logger, and event hooks. This keeps tests deterministic and avoids real timers or network calls.

## SQLite concurrency rules

### Atomic reservations for external side effects

A read-then-send-then-write cooldown is unsafe. Two callers can both observe an expired cooldown and both send.

Use a persistent lease keyed by the notification identity, such as:

```text
truck_id + tire_id + notification_level
```

Required flow:

1. Start `BEGIN IMMEDIATE` (or the library's immediate transaction variant).
2. Read the current cooldown and active lease.
3. Acquire/replace the lease with a unique token only when no unexpired lease exists.
4. Commit before awaiting the external HTTP request.
5. Concurrent callers that lose the reservation return/persist `SUPPRESSED`.
6. On success, update `last_notified_at` and release the lease by matching token.
7. On failure, release the lease by matching token without advancing cooldown.
8. Give leases an expiry so process crashes do not block forever.

Configure a bounded SQLite `busy_timeout`. Test with two independent database connections to the same file; testing twice through one connection does not prove multi-instance behavior.

### Consistent pagination

If a paginated response returns both `total` and `items`, execute `COUNT` and `SELECT` in the same read transaction/snapshot. Under WAL, separate autonomous reads can observe different database versions.

Use deterministic ordering with a unique tiebreaker:

```sql
ORDER BY occurred_at DESC, id DESC
```

When filtering events by notification delivery, define whether the API means any historical attempt or the latest attempt. If the response returns one delivery, filter on that same selected delivery. A CTE selecting `MAX(delivery.id)` per event keeps `COUNT`, `SELECT`, filter, and projection coherent.

## Durable transitions and side effects

- Persist reading/status changes and the corresponding transition event in one short transaction when they must be inseparable.
- Commit the event before calling Telegram, email, webhooks, or another external service.
- Never keep a SQLite write transaction open across an HTTP `await`.
- Record notification outcome separately as `SUCCESS`, `FAILED`, or `SUPPRESSED`.
- A notification failure must not delete or roll back the transition event.
- Avoid empty catches. Log a sanitized structured error with entity ID and phase while continuing other independent readings.
- Serialize or coalesce overlapping telemetry ticks. If multiple processes may run the cycle, add a persistent expiring cycle lease.

## Secret storage

For a locally managed bot token:

- encrypt with AES-256-GCM;
- use a fresh 12-byte IV for every encryption;
- store authentication tag and a versioned envelope;
- reject keys not exactly 32 bytes;
- return generic errors for wrong key, tampering, or unknown envelope version;
- never expose ciphertext, key material, token, or token-bearing URL through APIs.

### Atomic key publication

Exclusive creation of the final path is not enough: a concurrent reader can see a partially written file.

Safer local-filesystem pattern:

1. Create a unique temporary file in the same directory.
2. Write all 32 bytes, apply `0600` on POSIX, `fsync`, and close.
3. Publish without overwriting the winner using an atomic same-filesystem operation such as a hard link.
4. If publication loses with `EEXIST`, delete the temporary file and read the winner.
5. Clean temporary files on success and all recoverable failure paths.

Test the race with multiple synchronized workers and assert one complete key plus zero leftover temp files.

## Secure structured logging

Sanitizing ordinary log arguments is insufficient when the logger exposes extension points.

Protect and test:

- normal arguments and error objects;
- nested objects and arrays;
- URL/query/path values, including percent-encoded token separators such as `%3A`;
- `logger.child(bindings)`;
- `logger.setBindings(bindings)`;
- custom serializer return values;
- `formatters.bindings` return values;
- recursive child loggers.

For request logging:

- do not serialize request bodies by default;
- strip the query string when it may contain secrets;
- preserve only operational fields such as method, sanitized path, remote address, and status code.

Tests must inspect the final emitted JSON/text. Testing only an intermediate sanitized object misses Pino binding and formatter bypasses.

## Administrative test endpoints

A button that sends a test notification is still an external side effect. Protect it with:

- explicit confirmation in the payload;
- persistent rate limit;
- in-flight lease to collapse concurrent clicks;
- authentication/authorization when remotely reachable;
- CSRF/Origin checks as browser defense-in-depth.

Do not treat `Host` or `Origin` as authentication; non-browser clients can forge them. If the endpoint is intended to be local-only, verify the actual socket remote address is loopback, including IPv4-mapped IPv6. Validate Windows-to-WSL forwarding in the real deployment before relying on loopback-only access.

## Test matrix

Minimum tests for this class of system:

- exact threshold boundaries and non-finite readings;
- threshold precedence and missing-global behavior;
- PSI/base-unit preservation and visual conversion;
- transition/no-transition/recovery cases;
- database rollback after an induced mid-transaction failure;
- reseed after editing mutable identifiers;
- two-connection notification reservation race;
- lease expiry and failure release;
- persistent cooldown after reopening the database;
- consistent pagination snapshot under concurrent insert;
- latest-delivery filter consistency;
- atomic key creation with synchronized workers;
- final emitted logs through child/setBindings/serializers/formatters;
- explicit stale boundary (`>` versus `>=`);
- no real network calls, credentials, or timers in unit/integration tests.

Use RED-GREEN-REFACTOR. A concurrency test through one object/connection is not evidence of multi-instance safety.

## Verification checklist

- [ ] Backend is the only authority for classification.
- [ ] External side effects occur after durable commit.
- [ ] No transaction spans a network await.
- [ ] Cooldown/reservation is atomic across independent connections.
- [ ] Pagination count and rows share one snapshot.
- [ ] API filter semantics match the object returned.
- [ ] Token/key/ciphertext never appear in API or final log output.
- [ ] Logging extension points are covered by emitted-output tests.
- [ ] Local-only actions validate real connection locality or use authentication.
- [ ] Mock clock/random/transport are injected.
- [ ] Errors are isolated and observable, not silently swallowed.

## Session reference

See `references/tpms-sqlite-telegram-hardening.md` for a condensed worked example and regression checklist derived from a TPMS dashboard implementation.
