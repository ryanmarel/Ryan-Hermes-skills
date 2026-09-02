# Backlog audit→fix case study (2026-08-31)

Concrete instance of `maintenance-module-audit-fix` on the Backlog module (repo `/home/jm/github/manutencao-oficina-system`).

## What the audit found (docs vs reality)

- Docs/ledger: "16/16 done, promoção NÃO executada". Live DB: `importacao_historico` showed a real partial promotion on 2026-08-30 (4 BLG + 4 itens + 4 peças added, 467 staging lines ignored). Docs were wrong.
- Import discarded source data on promote: parent `data_identificacao` was the run timestamp instead of sheet DATA; `data_aplicacao` and observação were dropped; items stayed `IDENTIFICADO` even when sheet marked "JÁ APLICADO".
- UI confirmation counts diverged from backend: frontend grouped by TAG+PROBLEMA (no OS) while backend grouped TAG+PROBLEMA+OS; "candidatas de peça" counted promotable rows, not unique new parts.
- UI sent `linha_origem` as the staging id to the review endpoint; backend expects `BacklogStaging.id` (preview now returns it). First file they coincided by luck.
- No item state machine; PATCH could set final situation/etapa; any profile could write any item; baixa lacked required data/observação; BLG used max+1 (collision risk); item PECA didn't require catalog.

## Fixes applied (each tested before advancing)

- Import maps id date, aplicação date, observação; derives status from aplicação date or "JÁ APLICADO" marker.
- `_is_promotable` blocks SEM_ITEM and SEM_TIPO.
- Preview returns `id` (staging) + `os` + `peca_referencia`; frontend uses `id` and same TAG+PROBLEMA+OS grouping.
- `_protheus_in_catalog` flags conflict only when code maps to a different normalized name (allows legitimate reuse).
- Ordered item state machine (409 on regression / terminal mutation); closed backlog rejects new items + transitions.
- PATCH is cadastral (no final states); COR requires justificativa; OS swap validated to equipment.
- Mecânico restricted to assigned items (403 otherwise).
- Baixa requires `data_baixa`; observação final required when an item is CANCELADO.
- BLG numbers now via `sq_backlog_numero` sequence (migration `0024`) instead of max+1.
- Item PECA requires `peca_id` and takes a catalog snapshot.
- Frontend: progress/next-action use backend terminal set; auth normalizes `sub`/`id`; enum filters; history object serialization; debounced date edit; RBAC visual on + Novo.

## Final validation

- Backend pytest full suite 297/297 passed.
- tsc/eslint/build exit 0.
- DB unchanged (backlog=4, itens=4, staging=471); alembic head `0024`; API smoke ok.

## Still open

- Tenant/organization isolation on JWT + tables (AGENTS.md zero-trust wants it; not implemented).
- 26 Protheus codes with multiple descriptions in the real sheet — human review decision.
- Real formula detection coverage (`data_type='f'`) in tests.
- UI pagination for histórico global / Base de Peças and client-side CSV escaping.
