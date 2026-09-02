---
name: backlog-operacional-modulo
description: "Use ao trabalhar no módulo Backlog da Manutenção Oficina."
---

# Módulo Backlog Operacional — estado e como continuar

## Estado (implantado 2026-08-30)

Módulo Backlog concluído no plano `docs/superpowers/plans/2026-08-29-modulo-backlog-operacional.md` (16 tarefas, todas revisadas por subagente independente, sem Git). Ledger de progresso em `.superpowers/sdd/progress.md`.

## Onde fica

- Backend: `/home/jm/github/manutencao-oficina-system/backend/`
  - Migrações expand-only: `0021_backlog_operacional_v2`, `0022_backlog_staging_idempotency`, `0023_backlog_staging_revisao`.
  - Tabelas novas: `backlog`, `backlog_item_operacional`, `peca_catalogo`, `backlog_historico`; `backlog_staging` expandido.
  - Services: `app/services/backlog_domain.py`, `backlog_parts.py`, `backlog_import.py`, `backlog_queries.py`.
  - Routers: `app/routers/backlog.py`, `backlog_parts.py` (`/pecas`), `backlog_imports.py` (`/importacoes`).
- Frontend: `frontend/app/backlog/` — visão geral (`/backlog`), lista (`/lista`), novo (`/novo`), detalhe (`/[id]`), acompanhamento, aplicação, importação (`/importar`), peças (`/pecas`), histórico (`/historico`). Cliente: `components/backlog-api.ts`. CSS: `styles/backlog.css`.

## Modelo / regras de negócio

- BACKLOG pai com vários itens de PEÇA/SERVIÇO; cada item tem status próprio; a baixa só conclui quando todos os itens estão `APLICADO`/`CONCLUIDO`/`CANCELADO`.
- COR vem da OS e pode ser corrigida com `justificativa`; corrigir COR exige `cor_justificativa`.
- Importação agrupa por `TAG + PROBLEMA + OS` (chave `build_group_key`, SHA-256); linha sem PROBLEMA vai para fila de revisão.
- Base de Peças: nome + `codigo_referencia` + `codigo_protheus` correlacionados; inativar em vez de excluir; peça nova das importações entra como `CANDIDATA`.
- Números de Backlog: formato `BLG-00001`.

## Pendências registradas (não bloqueiam uso local)

1. **Concorrência do número BLG**: `_generate_numero` usa `max+1` sem retry — substituir por sequence/retry-on-conflict ANTES de produção.
2. Promoção da planilha real **não executada** (decisão humana pendente): ver abaixo.
3. Responsável exibido como `#id` (sem endpoint de usuários ainda).
4. Log de auditoria global sem RBAC fino (qualquer perfil autenticado).

## Como promover a planilha real (aguarda autorização humana)

Fonte somente leitura: `/mnt/c/Users/JM/Construtora Barbosa Mello SA/Arquivos Obra 148 - 2 - CONTROLE DE MANUTENÇÃO/18 - ARQUIVOS CONTROLE/TABELA BACKLOG.xlsx` (aba `BD`). SHA-256 `fa9b2a8555...`.

Preview validado: 471 linhas, 467 sem PROBLEMA, 23 sem Código Protheus, 1 sem item, 2 `#REF!` (3 bloqueadores).

Evidências já geradas: `reports/backlog_import_preview_2026-08-29.json` e `reports/backlog_import_inconsistencias_2026-08-29.csv` (células sanitizadas anti-fórmula).

Fluxo de promoção (nunca automática):
1. Backup do banco `pg_dump` (modo 700/600), prefixo `pre_backlog_import_real_`.
2. Preview via `/backlog/importar` (3 etapas) — não promove por si.
3. Revisar as 467 linhas sem PROBLEMA em lote (problema/OS/COR + justificativa).
4. Confirmação exige diálogo de contagens (Backlogs a criar, itens, bloqueadas, candidatas de peça).
5. `PATCH /backlog/importacoes/{id}/linhas` corrige lote; `POST .../confirmar` promove em transação idempotente.

Sempre criar backup do banco antes e nunca rodar downgrade no banco operacional (roundtrip de migration só em banco descartável).

## Comandos de teste (importante)

- Backend: `docker compose exec -T backend pytest -q` — **NÃO** usar `bash scripts/test-all.sh` nem `docker compose run --rm backend pytest`: falha `PermissionError: conftest.py` (infra de volume).
- Foco do módulo: `tests/test_backlog_{domain,rbac,parts,import_preview,import_confirm,queries}_api.py`.
- Frontend: `docker compose exec -T frontend npm run lint`, `npm run build`.
- E2E Playwright: `docker compose exec -T frontend npm run qa:visual -- tests/backlog-*.spec.ts` (container Alpine exige `PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH=/usr/bin/chromium`; cold-start do Chromium pode dar `Internal Vulkan error` — falha de infra, não do módulo).

## Evidência de saúde (2026-08-30)

- Backend pytest: 282 passed. Frontend lint/build: exit 0.
- `alembic current` = `0023_backlog_staging_revisao (head)`.
- Containers healthy; todas as rotas `/backlog/*` HTTP 200 sem 404/500. Documentação sincronizada com espelho Windows (hashes SHA-256 conferidos); Obsidian note `BackLog.md` atualizada.

## Regras do perfil (sempre)

- Desenvolvimento local apenas; NÃO executar operações Git sem autorização explícita.
- Backup simples 700/600 antes de editar arquivo existente.
- Validar com testes/execução real, nunca alegar sem evidência.
- Pytest usa banco clonado `manutencao_oficina_pytest_<pid>`; não tocar no banco operacional.
- Documentar no Obsidian (espelho: `/mnt/c/Users/JM/OneDrive - Construtora Barbosa Mello SA/Área de Trabalho/Sis. Manutenção/Obsidian Manutenção/Sistema Manutenção/`) e sincronizar com `python3 scripts/sync-documentacao-windows.py`.