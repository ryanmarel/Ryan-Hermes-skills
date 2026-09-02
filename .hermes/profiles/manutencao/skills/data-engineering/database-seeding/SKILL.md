---
name: database-seeding
description: Use when designing or reviewing repeatable database seeders.
version: 1.0.0
license: MIT
metadata:
  hermes:
    tags: [database, seed, fixtures, idempotency, testing]
    related_skills: [database-migrations, database-postgres-prisma]
---

# Database Seeding

Design initial/reference-data seeders that can run on every startup or deploy without duplicating rows, overwriting user edits, or corrupting parent-child relationships.

## When to use

Use this skill when:

- creating bootstrap data, demo fleets, lookup tables, roles, plans, tenants, devices, or fixtures;
- making a seeder safe to rerun after application data has been edited;
- reviewing `INSERT ... ON CONFLICT`, upsert, `find-or-create`, Prisma seed, Django fixtures, or SQLite bootstrap code;
- testing migration + seed behavior across process restarts;
- diagnosing counts that grow after reseeding.

For schema evolution and zero-downtime DDL, also use `database-migrations`. This skill focuses on seeded row identity and lifecycle.

## Core rule: seed identity must be immutable

Never identify a seeded row by a user-editable field such as TAG, display name, label, email alias, hostname, description, or icon path.

Prefer a dedicated immutable key:

```sql
CREATE TABLE trucks (
  id INTEGER PRIMARY KEY,
  seed_key TEXT UNIQUE,
  tag TEXT UNIQUE NOT NULL,
  model_name TEXT NOT NULL
);
```

Good seed keys are stable UUIDs, fixed codes, or a dedicated `seed_key`. Numeric IDs are acceptable only when the application reserves them and migrations cannot collide with existing rows.

The seeder should resolve the row and all child relationships through this immutable identity:

```sql
INSERT INTO trucks(seed_key, tag, model_name)
VALUES ('fleet-slot-01', 'CA-01', 'Model A')
ON CONFLICT(seed_key) DO NOTHING;

SELECT id FROM trucks WHERE seed_key = 'fleet-slot-01';
```

Do not use `ON CONFLICT(tag)` when `tag` can be edited. After an edit, rerunning the seed would insert a second row under the original default TAG.

## Decide ownership field by field

Document whether each seeded field is:

- **Seeder-owned:** reruns may reconcile it to the canonical value.
- **User-owned after creation:** reruns must preserve edits.
- **Derived:** recompute from authoritative inputs.

Default to create-only behavior for user-editable fields. Use `DO NOTHING` on the immutable seed key, then insert missing children without rewriting existing user values.

If reconciliation is required, update only explicitly seeder-owned columns:

```sql
ON CONFLICT(seed_key) DO UPDATE SET
  schema_version = excluded.schema_version,
  required_flag = excluded.required_flag;
```

Never use a blanket upsert that silently resets names, TAGs, thresholds, or operator configuration.

## Parent-child stability

1. Seed or resolve the parent by immutable key.
2. Read its database primary key.
3. Seed children using a stable child identity, such as `(parent_id, position)`.
4. Protect child uniqueness with a database constraint.
5. Run parent and child writes in one transaction.

Example:

```sql
CREATE UNIQUE INDEX tires_parent_position
ON tires(truck_id, position);
```

This prevents repeated seeds from adding a second child for the same logical slot.

## Required TDD sequence

Use vertical RED-GREEN cycles.

### Baseline idempotency

1. Seed an empty database.
2. Assert exact parent and child counts.
3. Run the seeder again.
4. Assert counts and stable identities are unchanged.

### Editable-key regression

1. Seed once.
2. Edit a user-owned natural key such as TAG.
3. Close and reopen the database or recreate the repository layer.
4. Run migrations and the seeder again.
5. Assert:
   - no extra parent or child rows;
   - the user edit remains;
   - associations still point to the original parent.

A test that merely reopens the database without rerunning the seeder does not prove seed idempotency.

### Transaction rollback

To prove rollback, induce a failure after the transaction has started and after at least one write. A payload rejected by pre-validation proves validation, not rollback.

Use a temporary database trigger, constraint violation on a later insert, or injected repository failure. Assert the preexisting dataset is byte/logically unchanged after the exception.

## Review checklist

- [ ] Every seed family has an immutable identity independent of editable fields.
- [ ] Database constraints enforce that identity.
- [ ] User-owned fields are preserved on rerun.
- [ ] Children use stable composite identities.
- [ ] First run and second run produce exact expected counts.
- [ ] A user-editable key is changed before a real reseed regression test.
- [ ] Reopen/restart behavior is tested when the seeder runs at bootstrap.
- [ ] Rollback tests fail inside the transaction, not before it.
- [ ] Seed values with operational meaning are asserted exactly, not only by row count.
- [ ] Seeder logs do not expose secrets or mutable identifiers as authoritative identity.

## Common pitfalls

### Mutable natural-key upsert

**Symptom:** Editing a TAG or name followed by restart creates a duplicate.

**Cause:** `ON CONFLICT(editable_column) DO NOTHING` no longer matches the original row.

**Fix:** conflict and lookup by immutable seed identity.

### Count-only test

**Symptom:** The seeder passes on a fresh database but fails after normal operator edits.

**Cause:** tests only run seed twice without changing user-owned values.

**Fix:** mutate, close, reopen, migrate, reseed, then verify counts and preservation.

### Destructive reconciliation

**Symptom:** User configuration resets on every process start.

**Cause:** broad upsert updates all columns.

**Fix:** separate seeder-owned and user-owned columns; update only the former.

### Fake rollback coverage

**Symptom:** a test named rollback passes although no transaction began.

**Cause:** invalid input was rejected during pre-validation.

**Fix:** inject a deterministic failure during a later transactional write.

## Reference

See `references/idempotent-editable-seed-regression.md` for a compact regression recipe based on a validated mutable-TAG duplication failure.
