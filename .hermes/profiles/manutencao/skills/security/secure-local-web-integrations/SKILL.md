---
name: secure-local-web-integrations
description: Use when local web apps trigger bots or external actions.
version: 1.0.0
metadata:
  hermes:
    tags: [security, local-webapp, sqlite, telegram, logging, concurrency]
    related_skills: [security-review-webapp, security-audit, deployment-patterns]
---

# Secure Local Web Integrations

## Overview

Use this skill when a local or WSL-hosted web application stores secrets, triggers external side effects such as bot messages, keeps state in SQLite, or exposes administrative/test endpoints. Treat “local” as a deployment property, not an authorization mechanism.

The goal is to verify concrete end-to-end guarantees at concurrency and serialization boundaries, not only validate happy-path functions.

## Mandatory workflow

### 1. Map trust and process boundaries

Identify:

- browser, API process, database connections and external service;
- whether the server binds loopback or `0.0.0.0`;
- Windows-to-WSL forwarding behavior;
- single-process assumptions versus multiple processes/connections;
- every route that produces an external side effect.

Do not accept `Host` or `Origin` as authorization. They are browser defenses and are forgeable by direct HTTP clients. A local-only operation must verify the real socket peer is loopback or require actual authentication/authorization.

### 2. Protect secrets at rest and in motion

- Use authenticated encryption such as AES-256-GCM with random IVs and versioned envelopes.
- Keep the encryption key outside the database and repository.
- Publish a newly generated key atomically: write an exclusive temporary file in the same directory, set permissions, flush and close, then publish without overwriting a winner.
- Test concurrent creators and verify no partial key or orphan temporary file remains.
- Never return token, ciphertext, auth tag, key material or token-bearing URLs from APIs.

### 3. Audit the final logging boundary

Sanitizing ordinary log arguments is insufficient. Verify the actual emitted JSON/text for:

- normal log arguments;
- child logger bindings;
- `setBindings()`;
- custom serializers, including their return values;
- `formatters.bindings` and other formatter outputs;
- nested objects, arrays, errors and URLs;
- literal and percent-encoded token forms.

Preserve required object identity only until the serializer consumes it; sanitize the serializer/formatter result before final emission. Test recursive child loggers and ensure the input object is not mutated.

### 4. Make anti-flood atomic

A sequential cooldown test does not prove concurrency safety.

- Reserve the key `(resource, item, notification_level)` persistently before the external call.
- Use a short expiring lease/reservation.
- Competing calls must become `SUPPRESSED`, not throw a database busy error.
- Failure releases the reservation; success updates `last_notified_at` and clears the lease.
- A priority transition may bypass an old cooldown but never an active lease.
- Do not hold a SQLite transaction while awaiting the network.
- With SQLite/WAL, acquire the write lock before decision reads (`BEGIN IMMEDIATE` or the library equivalent) and configure a bounded busy timeout.
- Test with two independent database connections to the same file and a blocked transport; assert exactly one external call.

### 5. Secure test/admin routes

For endpoints such as “send test notification”:

- require explicit confirmation in the payload;
- rate-limit persistently;
- use an in-flight lease to prevent concurrent sends;
- require authentication, or for genuinely local-only use, verify the real socket peer is loopback;
- keep Host/Origin checks as additional browser defenses, never the sole authorization;
- test forged local headers over a non-loopback peer;
- validate Windows-to-WSL localhost forwarding before deployment and never silently relax the check.

### 6. Keep read models internally consistent

- Run pagination `COUNT` and page `SELECT` inside one read snapshot.
- Define relation semantics explicitly: if the response projects the latest delivery, filters must apply to that same latest delivery.
- Add filter-only values such as `NONE` to shared API types.
- Test concurrent inserts through a second database connection.

## Review gates

A task is not approved until both are true:

1. Specification compliance is approved.
2. Code/security quality is approved.

Critical and important findings require a regression test, a fix, and an independent re-review of the full task diff. Minor findings go into a durable backlog for final review.

## Evidence requirements

Prefer tests that inspect real boundaries:

- emitted JSON rather than pre-serialization objects;
- two SQLite connections rather than two calls sharing one connection;
- concurrent `Promise.all` with a blocked transport;
- reopened databases for persistence;
- remoteAddress simulation for local-only routes;
- percent-encoded fixtures in strings, URLs and paths.

See `references/local-bot-sqlite-hardening.md` for concrete attack cases and regression recipes.

## Pitfalls

- `writeFile(..., flag: 'wx')` is exclusive but does not by itself publish complete content atomically to readers.
- A deferred SQLite transaction can fail with `SQLITE_BUSY_SNAPSHOT` when promoted after another writer commits.
- A global `WeakSet` may misclassify shared references as circular; track the active recursion stack or clone map.
- A logger facade that sanitizes methods but exposes unsanitized child options still leaks through serializers or formatters.
- “Only accessible on localhost” is unproven until socket peer behavior is tested in the real WSL/network mode.
