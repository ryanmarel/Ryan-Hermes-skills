---
name: maintenance-module-audit-fix
category: software-development
description: "Audit a Manutenção Oficina module vs docs; fix findings."
---

# Maintenance Module Audit → Verified Fix Loop

## When to use

Use when Ryan asks whether a Manutenção Oficina module (Backlog, Equipamentos, Horímetros, etc.) matches its design, to check parameters/calculations, to test all functions, or to verify an import — and then to fix what the audit finds, testing each fix before advancing ("teste cada uma antes de passar para a próxima").

Load alongside: `maintenance-system-requirement-audit` (evidence matrix), `qa-automation-manutencao` (test gates), `maintenance-system-lean-development` (safe-patch/dev patterns).

## Core principle: the database is the source of truth, not the docs

The most valuable audit finding is a divergence between what docs/ledger claim and what live data shows. A module can be declared "concluído" while a real promotion already ran (counts in `importacao_historico`) that docs still call "não executado"; import rows carry dates/status that official tables silently dropped; or the UI computes an indicator differently from backend SQL. So: extract acceptance criteria from the plan/spec, then verify independently against the DB and a real spreadsheet parse. Never trust a prior agent's "done" summary.

## Evidence-first audit (before touching code)

1. Load the plan + spec; extract acceptance criteria into a checklist.
2. Inspect the LIVE database: alembic head, table counts, promoted rows, `importacao_historico`, staging status distribution.
3. Parse the real source spreadsheet independently (openpyxl with both `data_only=True` and `data_only=False` to see formulas), compare counts to stored `reports/*preview*.json`.
4. Call the exact APIs the UI uses; compare returned totals/fields to raw SQL.
5. Read the frontend components computing derived values (progress %, next-action, import-confirmation counts) against backend semantics.
6. Run focused tests + full suite + tsc/eslint/build; record real numbers.

Optionally fan out parallel subagents (requirements matrix, backend domain, import pipeline, frontend contracts, tests/security) with strict "cite file:line, alter nothing, no Git" instructions; consolidate before changing anything.

## Fix discipline: one block, test it, then advance

1. Group findings by dependency (import bugs first, then domain/security, then UI).
2. Back up the DB (`pg_dump --format=custom`) and each file edited (`cp f f.bak.$(date +%s)`).
3. Apply one logical block (e.g. all import fixes), run the FOCUSED tests, then add a regression test that proves the fix.
4. Only when green, mark the block done and start the next.
5. Finish with the full backend suite, tsc/eslint/build, a container restart so the backend loads code+migrations, and an API/health smoke.

## Reusable pitfalls (from the Backlog fix)

- **Pydantic Enum in `str()`**: `str(situacao)` returns the enum repr (`BacklogSituacao.CONCLUIDO`), not `'CONCLUIDO'`. Use `getattr(value, 'value', value)` before string comparison. Symptom: a guard meant to reject a state never fires.
- **Alembic `setval(seq, 0, true)` fails** when the table is empty/truncated in a roundtrip clone (sequence `START 1` rejects 0). Guard `if current_max > 0:` before `setval` so downgrade→upgrade roundtrip tests pass.
- **Cloned pytest DB is shared across test files**: two test files inserting a part with the same normalized code collide on a unique constraint (`IntegrityError ..._normalizado` only in the full suite). Give each test file its own seed-code prefix.
- **`CREATE DATABASE ... WITH TEMPLATE`** (roundtrip tests) inherits migration state — assert the new alembic head explicitly and re-check the roundtrip test after adding a migration.
- **Login vs `/auth/me` user shapes differ**: login returns `user.id`, `/auth/me` returns JWT `user.sub`. Normalize in the auth provider (expose `sub` with `id` fallback) or per-user scoping breaks only after a fresh login.
- **State machine**: use an explicit ordered status list; reject regression and mutation from terminal states (409). API is the barrier, not the UI.
- **Derived UI values must match backend terminal set** (e.g. progress counts APLICADO/CONCLUIDO/CANCELADO, not a subset).
- **Closed/final records are immutable**: reject new items and item transitions by checking the parent's situation/etapa on the write path.
- **Incremental date inputs** fire onChange per keystroke; debounce and only persist a complete date, or you emit invalid 422 PATCHes mid-typing.
- **Append-only audit history blocks cleanup DELETEs**: a record-level trigger (in Backlog it's `trg_backlog_historico_append_only`, not the name in the error message/py function) raises and aborts the whole transaction on any `DELETE`/`UPDATE` of the audit table. To purge an import chain you must, in ONE transaction: `ALTER TABLE backlog_historico DISABLE TRIGGER trg_backlog_historico_append_only;` → delete in FK order (historico, item, parent, part, staging, raw/aba/arquivo, import_history) → `ENABLE TRIGGER ...;` → COMMIT. If COMMIT fails nothing is written (transaction aborts). Always re-enable; verify `tgenabled='O'` and that unrelated data (equipamentos, other modules' import files) is untouched.

## Cleaning imported data (purge a module's import chain)

1. Back up first: `pg_dump --format=custom` (on the host path) with a `pre_clean_..._<stamp>` prefix + `.sha256`.
2. Map the chain before deleting: which backlogs have `origem='IMPORTACAO'`, their items, `peca_catalogo` with `origem='IMPORTACAO'`, `backlog_staging` rows and which `importacao_arquivo` they belong to, `importacao_historico` rows with the module's `tipo`. Remove ONLY that file's chain so other modules' import files/history survive.
3. Delete inside a single transaction in FK order (see pitfall above re: the append-only audit trigger).
4. Verify after: target counts = 0; unrelated tables unchanged; BLG sequence (`sq_backlog_numero`) still coherent (next `BLG-NNNNN`); trigger `tgenabled='O'`.

## Import-mapping correctness

When an import loses data, the row→official mapping is almost always incomplete. Every source column needs a destination: id date, aplicação date, observação, and a derived status from marker columns (e.g. "JÁ APLICADO"). Derive item status from the aplicação date or the marker, and set the parent's identificação from the source event date — not the import run timestamp.

See `references/auditoria-correcoes-2026-08-31.md` for the concrete Backlog findings + fix summary.
