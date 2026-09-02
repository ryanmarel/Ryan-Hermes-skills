---
name: local-operational-webapp-security
description: Use when securing local React/Node/SQLite operational apps.
version: 1.0.0
platforms: [windows, linux, wsl]
metadata:
  hermes:
    tags: [security, nodejs, sqlite, wsl, secrets, logging]
    related_skills: [security-review, security-review-webapp, deployment-patterns]
---

# Local Operational Web App Security

## Purpose

Use this skill when building or reviewing a local operational dashboard or monitoring service with a browser frontend, Node/Express backend, SQLite persistence, WSL deployment, and locally stored integration secrets.

The governing rule is: the backend owns classification, persistence, secrets, and external notifications; the browser receives only sanitized operational state.

## Mandatory workflow

1. Define immutable database identities separately from editable operator labels.
2. Write adversarial tests before implementation.
3. Keep tokens and encryption keys outside browser payloads and logs.
4. Publish local key material atomically for concurrent process startup.
5. Validate and localize the complete public error envelope.
6. Redact decoded and encoded forms of secrets recursively.
7. Run an independent security review after functional tests pass.

## SQLite seed idempotence

Never identify seeded rows by an operator-editable field such as `tag`, `name`, or `label`.

Use an immutable identity such as a fixed primary key or dedicated seed key. Upsert and subsequent lookup must use that immutable identity. Otherwise editing a TAG and rerunning the seed can create duplicate equipment and dependent rows.

Required regression:

1. Seed the expected fleet.
2. Edit an operator-facing TAG.
3. Close and reopen the database.
4. Run migration and seed again.
5. Assert the exact original equipment/tire counts and the edited TAG.

Also assert exact required seed values, not only counts: units, labels, positions, pressure defaults, and thresholds.

## Public API validation

A localized top-level error is insufficient if field details expose library defaults in another language.

- Pre-validate domain-specific required fields when they require a specific error code.
- Map schema issue codes to public localized messages.
- Cover missing fields, nulls, wrong types, empty strings, unknown keys, limits, and malformed formats.
- Reject invalid batches before writes, but also test rollback after a real failure inside the transaction.

For transaction tests, induce a deterministic database error after at least one write, then compare the complete before/after state.

## Local secret storage

Use AES-256-GCM with:

- exactly 32-byte key;
- random 12-byte IV per encryption;
- authentication tag;
- versioned envelope;
- generic decryption failures that do not include key, token, ciphertext, or provider URL.

The frontend must receive only `configured`, activation state, and an optional short mask. Never return the complete token.

### Atomic key publication

Exclusive creation of the final file with `wx` is not enough: another reader can observe a visible but partially written file.

Use this sequence:

1. Create a unique temporary file in the same directory.
2. Write all key bytes.
3. Apply `0600` on POSIX.
4. `fsync` and close.
5. Publish without overwriting an existing winner using an atomic same-filesystem operation, such as a hard link.
6. If publication loses an `EEXIST` race, remove the temporary file and read the winner.
7. Clean temporary files on all error paths.

Test with multiple synchronized workers and assert they all receive the same complete 32-byte key. WSL/Linux tests must verify `0600`; Windows ACL behavior is platform-specific.

## Secret-safe logging

Redaction must cover:

- direct token values;
- Telegram `/bot<TOKEN>/...` paths;
- query parameters under both sensitive and ordinary keys;
- `%3A` and `%3a` encoded token separators;
- URL objects, errors, arrays, nested objects, and free-form strings;
- ciphertext and key-like fields where applicable.

Do not mutate the input object. Distinguish shared references from actual cycles: a global `WeakSet` without removing the active node can falsely replace a repeated non-cyclic object with `[Circular]`. Use an active traversal stack or an origin-to-clone `WeakMap`.

Request logging must omit request bodies and query strings unless an explicit allowlist proves them safe.

## Review gates

Functional tests passing does not complete security work. Require a separate review that tries to falsify:

- idempotence after editable metadata changes;
- complete localization of nested public errors;
- concurrent key initialization;
- encoded secret leakage;
- rollback after an in-transaction failure;
- shared-reference and cyclic-object handling.

Critical and Important findings block the next implementation task. Add regression tests before fixes, rerun the focused suite, then review the complete task diff again.

## Verification checklist

- [ ] Seed identity is immutable and independent of TAG/name.
- [ ] Reseed after TAG edit preserves exact row counts.
- [ ] Public error codes and every field message are localized.
- [ ] Transaction rollback is tested with an internal write failure.
- [ ] Token never reaches frontend responses.
- [ ] AES-GCM key/IV/tag sizes are exact.
- [ ] Concurrent startup cannot observe a partial key.
- [ ] POSIX key mode is `0600`.
- [ ] Redaction catches literal and percent-encoded secrets.
- [ ] Shared references remain valid and cycles terminate.
- [ ] Logger omits body/query and sanitizes nested errors.
- [ ] Independent review approves both specification and quality.

## Reference

See `references/secure-local-secrets.md` for compact Node/SQLite test and implementation patterns derived from validated review findings.
