---
name: secure-node-notification-services
description: Use for secure Node notification services and anti-flood.
version: 1.0.0
license: MIT
metadata:
  hermes:
    tags: [nodejs, security, notifications, telegram, concurrency, logging]
---

# Secure Node Notification Services

## Purpose

Build and review Node.js notification services that hold provider credentials, suppress duplicate alerts, expose operational test endpoints, and write logs without leaking secrets. The patterns apply to Telegram, Slack, Teams, SMS and webhook-based integrations.

Use this skill when a service combines any of:

- encrypted API tokens or bot credentials;
- cooldown/anti-flood state;
- concurrent async notification attempts;
- a “send test” HTTP endpoint;
- Pino or another structured logger;
- SQLite-backed local operation.

## Mandatory workflow

1. Define the public configuration contract without exposing encrypted fields.
2. Write security tests before implementation, including emitted log bytes and concurrent calls.
3. Encrypt credentials at rest with an authenticated cipher.
4. Publish local key material atomically.
5. Reserve an anti-flood slot atomically before awaiting network I/O.
6. Protect test-send endpoints separately from ordinary alert flow.
7. Sanitize at every logger extension point that can pre-serialize bindings.
8. Verify with concurrency tests, tamper tests, actual serialized log output and restart persistence.

## Credential storage

### Authenticated encryption

Use AES-256-GCM with:

- exactly 32-byte keys;
- a fresh random 12-byte IV per encryption;
- the authentication tag stored with ciphertext;
- a versioned envelope;
- generic public errors for bad key, unknown version or tampering.

Never return the token, ciphertext, auth tag, key path or provider URL containing the token through REST responses or logs. A settings response may return only `configured: true` and a short non-sensitive mask.

### Atomic key publication

Exclusive creation alone is not enough: a final file opened with `wx` is visible before all bytes are written. For concurrent process startup:

1. Create an exclusive temporary file in the final directory.
2. Write the complete key.
3. Apply mode `0600` on POSIX.
4. `fsync` and close it.
5. Publish without overwriting the winner, using an atomic same-filesystem operation such as a hard link.
6. If publication loses with `EEXIST`, remove the temporary file and read the winning key.
7. Clean temporary files on success and failure.

Test with multiple synchronized worker processes. Assert one complete key, no partial reads and no leftover temporary files.

## Atomic anti-flood

A check-then-send-then-update sequence is unsafe because two concurrent calls can both pass the check before either updates the cooldown.

Use a persistent reservation per logical notification key, commonly:

```text
resource_id + sensor_id + notification_level
```

Required behavior:

- acquire the reservation atomically in SQLite before network I/O;
- give reservations a short expiration so crashed workers do not block forever;
- concurrent callers that lose the reservation become `SUPPRESSED`;
- release the reservation after transport failure;
- only success updates `last_notified_at`;
- a “new critical transition” may bypass an old cooldown but must not bypass an active reservation;
- persistence must survive process reconstruction/restart.

Use a conditional UPSERT or compare-and-set transaction. Test with `Promise.all` and a deliberately blocked transport; exactly one call may reach the provider.

## Operational test endpoints

A test-send endpoint is a separate flood surface. Do not assume the normal alert cooldown protects it.

Require all of:

- explicit confirmation in the request body;
- persistent rate limiting;
- an in-flight lock for concurrent requests;
- local Host/Origin validation when the application is intentionally local-only;
- authentication and CSRF protection if exposed beyond loopback/local browser access;
- sanitized error responses.

Test sequential and concurrent requests and assert exactly one provider call within the window.

## Secret-safe structured logging

Sanitizing ordinary log arguments is insufficient when the logger exposes child bindings or pre-serialization hooks.

For Pino-compatible loggers, cover:

- direct log arguments;
- recursive objects, arrays, URLs and `Error` instances;
- `logger.child(bindings)`;
- `logger.setBindings(bindings)`;
- outputs returned by custom serializers, including `req` and `res`;
- outputs returned by `formatters.bindings`;
- recursive child loggers;
- percent-encoded tokens such as `%3A` and `%3a`;
- request logging without bodies or query strings.

If a serializer must receive the original request/response object, sanitize the serializer's returned value before final serialization. If `formatters.bindings` is supported, sanitize its returned bindings as well. Preserve shared references; only actual cycles should become `[Circular]`.

Tests must inspect the JSON text actually emitted by the logger. Testing only an intermediate sanitized object misses Pino extension-point bypasses.

## API contract checks

- Allowed notification levels should be modeled as exact permitted sets, not only an enum array. For example, if critical must always be enabled, reject both `[]` and `['WARNING']`.
- Partial updates must define whether an omitted token preserves the existing credential.
- Provider transport must be injectable for tests.
- Use a bounded timeout and sanitize provider errors before persistence or response.
- Notification failure must not terminate the telemetry/event pipeline.

## Review checklist

- [ ] Cipher is authenticated and envelope versioned.
- [ ] Key publication is atomic for concurrent readers.
- [ ] Temporary key files are always cleaned.
- [ ] REST never returns token/ciphertext/key material.
- [ ] Reservation is acquired before awaiting transport.
- [ ] Concurrent alert test reaches transport exactly once.
- [ ] Failure releases reservation; success alone advances cooldown.
- [ ] Test-send endpoint has its own confirmation and throttling.
- [ ] Log tests inspect emitted bytes for every supported extension point.
- [ ] Percent-encoded secrets are redacted.
- [ ] Request logs omit body and query string.
- [ ] Provider failure is isolated from the main processing loop.

## Reference

See `references/node-pino-sqlite-hardening.md` for concrete regression scenarios and review probes.
