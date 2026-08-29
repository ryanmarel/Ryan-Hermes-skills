---
name: manual-maintenance-modules
description: Use when maintenance modules need manual data entry.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [maintenance, pcm, manual-entry, spreadsheet-pivot, fastapi, frontend]
---

# Manual Maintenance Modules

## When to Use

Use this skill when Ryan asks to develop, convert, or refine maintenance/PCM modules that should be launched manually in the system instead of pulling data from spreadsheets.

Typical modules:

- Preventivas
- Backlog
- Horímetros
- OS/apontamentos
- Inspeções
- Falhas/paradas
- Materiais/custos

## Core principles

1. Treat “não puxar da planilha” as a product direction change, not a visual-only change.
2. Preserve the official equipment master data unless Ryan explicitly asks to change it.
3. Disable auto-import paths before truncating imported module data, otherwise the next API call can repopulate the tables.
4. Never generate OS automatically unless Ryan explicitly defines the rule.
5. Never unlock or invent KPIs from manually-created forms until the required real data exists.
6. Keep the module usable when empty: show a clear launch form, empty state, and zero-count cards.
7. Use TDD for every new manual creation endpoint.

## Workflow

1. Confirm scope from the user’s instruction:
   - which modules should stop pulling spreadsheets;
   - which modules remain spreadsheet-backed, usually equipment master data;
   - whether existing manually-entered rows must be preserved.
2. Before destructive database work, create a SQL backup and record path/hash in the final reply.
3. Add/adjust tests first:
   - list endpoint returns zero when the module is empty;
   - metadata says manual source, not spreadsheet/read-only source;
   - auto-import does not repopulate tables;
   - POST creates a manual record;
   - missing equipment returns 404;
   - no OS is generated automatically.
4. Disable import refill paths:
   - `ensure_*_imported()` or equivalent should return without reading CSV/XLSX;
   - summary/list endpoints must not read source files for manual modules.
5. Remove imported data only after backup:
   - truncate imported staging/item tables for the affected module;
   - preserve equipment, internal OS, and unrelated tables.
6. Update API metadata and copy:
   - prefer `*_manual`, `*_manuais`, `lancamento_manual`;
   - remove `read-only`, `RAW`, spreadsheet filename badges, and old imported counts.
7. Build the first manual form:
   - select official equipment;
   - include the smallest operational fields needed;
   - submit to POST endpoint;
   - show success message explicitly saying no OS was generated when relevant.
8. Validate:
   - backend full tests;
   - frontend lint/build;
   - QA visual;
   - direct API/banco count checks for destructive migrations.

## Manual Preventivas pattern

For a manual preventive launch:

- `POST /api/v1/preventivas`
- Required minimum:
  - `equipamento_id`
  - `atividade_manutencao`
  - `servico`
- Useful optional fields:
  - `sequencia`
  - `tipo_acompanhamento`
  - `horas_dias`
  - `data_ultima`
  - `data_proxima`
  - `data_realizada`
  - `horas_dias_restantes`
  - `responsavel`
  - `observacao`

Implementation pattern:

1. Validate equipment exists.
2. Create source/staging row with `origem_planilha = 'lancamento_manual'` or equivalent manual marker.
3. Create plan row.
4. Create occurrence/programming row.
5. If `data_realizada` is present, create execution row with manual status.
6. Return `gera_os: false`.

## UI guidance

Use operational language:

- `Lançar preventiva`
- `Modo manual`
- `Registros lançados no sistema`
- `Origem do lançamento`
- `Ordem de cadastro`

Avoid stale spreadsheet language after conversion:

- `read-only`
- `planilha` as the active source
- `TABELA BACKLOG.xlsx`
- `Horimetros.xlsx`
- old counts such as 1.810, 471, 1.275
- `RAW preservado` unless the module is intentionally read-only again

## Pitfalls

- If tests create real rows in the development database, make them clean up by unique service/description before and after the test.
- Updating labels is not enough; if auto-import remains enabled, empty manual modules will refill on API access.
- Do not repurpose imported/staging table names in UI copy. They can stay as internal implementation details but should not define the product language.
- After truncating modules, linked summaries such as “Vínculos” and equipment “Prontuário” must also expect zeros.

## References

- `references/manual-preventivas-backlog-horimetros-2026-08.md` — session-specific details from converting Preventivas/Backlog/Horímetros to manual mode and adding manual preventive launch.
