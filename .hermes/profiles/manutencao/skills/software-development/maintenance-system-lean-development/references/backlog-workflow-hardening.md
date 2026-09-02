# Backlog workflow hardening (audit fix 2026-08-31)

Concrete, tested corrections applied during the 2026-08-31 audit→fix pass on the
Manutenção Oficina Backlog module. Each block was applied and tested in isolation
before the next (user's requirement). Cross-cutting, reusable rules are summarized
in the umbrella SKILL.md section "Operational workflow hardening"; this file holds
the concrete file/behavior detail a future fix in the same module can copy.

Scope: `backend/app/services/backlog_import.py`, `backlog_domain.py`,
`backlog_queries.py`, `backlog_schemas.py`, `backend/app/routers/backlog.py`,
`frontend/app/backlog/components/import-review.tsx`.

## Audit taught: verify reality against the DB, not report files

The module's own docs and `reports/backlog_import_preview_2026-08-29.json` said
`promovido:false` / "promoção não executada". The live DB proved otherwise:
`importacao_historico` (model `ImportHistory`, table `importacao_historico`)
recorded a real, already-executed partial promotion (4 Backlogs BLG-00001..4,
4 itens, 4 peças; 467 linhas ignoradas; staging lines 164,337,338,340;
`importacao_arquivo` id 6 / hash `fa9b2a8555...`).

Lesson: a claim that a spreadsheet "was not imported" is only trustworthy after
querying `importacao_historico` (and `backlog_staging.status_revisao='PROMOVIDO'`)
against the live base, not after trusting a stale report or prose. When a legacy
test (`test_backlog_real_api.py`) asserts staging is empty but real staging now
has rows, the test must be reconciled with reality (decide/cleanup the promoted
data, then fix the test) — do not leave a green-over-empty assertion in place.

## A1 — preserve source data in import promotion

`confirm_backlog_import` was turning into a data-lossy insert:
- `data_evento` (sheet column A/DATA) was not copied to `Backlog.data_identificacao`;
  the DB defaulted to promotion time, corrupting age buckets and "mais de 30 dias".
- `data_aplicacao` (col M) and `observacao` (col O) were dropped, so imported
  completed items came out `IDENTIFICADO` with no application date.
- Fix: set `Backlog.data_identificacao=_parse_date_str(first.data_evento)`; on the
  item set `data_aplicacao`, `observacao`, and derive status from
  `data_aplicacao` present OR column S (`CHEGADA A MAIS DE 30 DIAS`) value
  `JÁ APLICADO`/`JA APLICADO` → `CONCLUIDO` (fallback to `data_evento` for the
  application date when only the flag is set), else `IDENTIFICADO`.

## A2 — incomplete rows must not promote

`_is_promotable` only guarded formula-blockers + equipamento + problema, so a row
with `SEM_ITEM`/`SEM_TIPO` could promote as `PECA` with `PEÇA SEM NOME`. Added
`SEM_ITEM` and `SEM_TIPO` to the reject set. Keep `mensagens_validacao` on the
staging row as the source of truth for promotability.

## A3 — preview/UI must share the staging id, not the line number

The backend `PATCH /importacoes/{id}/linhas` expects `BacklogStaging.id`
(`linha_ids`), but the preview returned only `linha_origem` and the frontend sent
that as `linha_ids`. It worked only by coincidence on first load. Fix:
- preview returns `'id': staging.id` per line (keep `linha_origem` for display);
- frontend selects/toggles/reflects by `l.id ?? l.linha_origem` via a `lineKey()`
  helper passed into the review table, and sends those ids in `linha_ids`.

## A4 — confirmation counts must match the backend grouping exactly

The dialog's "Backlogs a criar" grouped by `TAG+PROBLEMA` while the backend groups
by `TAG+PROBLEMA+OS`; "Candidatas de peça" equaled the number of promotable lines.
Fix:
- preview also returns `os` (staging `os_revisada`) and `peca_referencia`;
- frontend `backlogsACriar = new Set(TAG|problema|OS).size`;
- `candidatasPeca = new Set(promotable.map(l => peca_referencia)).size` (unique
  parts, not lines).
- `blocked` recomputed as `!promotable.includes(l)` so non-promotable review rows
  count as blocked, while a separate `visibleBlocked` shows only BLOQUEADOR badges.

## A5 — part reuse vs conflict

`_protheus_in_catalog(codigo, nome_normalizado)`: only a `CODIGO_PECA_CONFLITANTE`
(blocker) when the existing catalog code points to a DIFFERENT normalized name.
Same normalized name ⇒ legitimate reuse (returns False, no blocker). Call site
passes the normalized name split from the sheet description.

## B1/B5 — item state machine + frozen backlog

- `_ITEM_STATUS_ORDER` linear order + `_validate_item_transition`: reject
  regression (index decreases) and mutation of a final state (`APLICADO`/
  `CONCLUIDO`/`CANCELADO`). `CANCELADO` needs motivo, handled by caller.
- `_finished_situations(*situations)`: `CONCLUIDO/CANCELADO` (situacao or etapa)
  rejects `transition_item` and `add_backlog_item`.

## B2 — generic PATCH must not be a backdoor to final states

`update_backlog` (the generic PATCH) now:
- 409 if `situacao`/`etapa` set to a final value
  (`CONCLUIDO/CANCELADO/SUSPENSO`); final transitions must go through
  `close_backlog` (baixa) / dedicated commands.
- requires `cor_justificativa` when `cor` changes, preserving `cor_origem`.
- validates `os_interna_id` belongs to `backlog.equipamento_id`.
Enum values arrive as `BacklogSituacao.X`; compare via `getattr(v,'value',v)`.

## B3 — mecanico only on assigned items

`transition_item(..., role)` 403s a `mecanico` unless the item is already assigned
to them, or the same call self-assigns (`mecanico_responsavel_id == usuario_id`).
admin/pcm pass any item. Two routers (PATCH `/itens/{id}` and
`POST /itens/{id}/transicao`) both pass `role=str(auth.get('role') or '')`.

## B4 — close (baixa) completeness

`close_backlog` now requires `data_baixa` explicitly, requires a responsável, and
requires `observacao_final` when any item is `CANCELADO`. Existing tests that
called baixa without `data_baixa` had to add it.

## B6 — concurrent BLG numbering via sequence

Replace `max(numero)+1` computed in Python (race → duplicate under concurrent
writes) with a Postgres sequence:

- Migration `0024_backlog_numero_sequence`: `CREATE SEQUENCE sq_backlog_numero`;
  read current max over `backlog.numero` (parse leading int from `BLG-`), seed
  `setval(sq, max, true)`; `down_revision=0023_backlog_staging_revisao`.
- `_generate_numero` does `SELECT nextval('sq_backlog_numero')` (atomic); keep a
  `try/except` fallback to the old max+1 only for DBs that haven't applied 0024
  (e.g. some test clones), so it degrades gracefully instead of 500.
- Apply with `docker compose exec -T backend alembic upgrade head` after a DB
  backup. Verify: `SELECT last_value FROM sq_backlog_numero` should equal the max
  existing BLG number; `SELECT nextval(...)` returns max+1.

## Testing discipline

Backend `test_backlog_real_api.py`'s staging-empty assertion now fails by design;
when the promoted data is real, either clean it or fix the test. Added focused
tests for each correction (A1 preservation, A2 blocking, A5 reuse, B1
regression/final-state, B3 assignment, B2 PATCH guards, B4 baixa requirements)
and asserted they pass green in the cloned pytest DB before moving to the next
block. The user explicitly asked to test each change before advancing.
