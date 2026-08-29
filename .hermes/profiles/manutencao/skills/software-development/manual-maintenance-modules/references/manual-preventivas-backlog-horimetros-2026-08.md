# Manual maintenance module pivot — Preventivas/Backlog/Horímetros

## Context

Ryan changed direction for three modules: Preventivas, Backlog and Horímetros should no longer be populated from existing workshop spreadsheets for now. They should become manual-entry modules inside the system.

Equipment master data remains spreadsheet-backed from the validated `Base Atual.xlsx` source.

## Validated implementation pattern

1. Create SQL backup before removing imported records.
2. Add failing tests proving the modules start empty/manual and do not reimport spreadsheet rows.
3. Disable auto-import functions before truncation:
   - `ensure_preventive_controlled_import()`
   - `ensure_backlog_imported()`
   - `ensure_horimeters_imported()`
4. Truncate only affected imported module tables:
   - `preventiva_staging`
   - `preventiva_plano`
   - `preventiva_ocorrencia`
   - `preventiva_execucao`
   - `backlog_staging`
   - `backlog_item`
   - `horimetros`
5. Update API metadata:
   - `preventivas_manuais`
   - `backlog_manual`
   - `horimetros_manuais`
6. Update visual copy and QA tests to remove old spreadsheet/read-only language.
7. Add manual creation flows incrementally, starting with TDD.

## Manual preventive launch details

A working first implementation used:

```text
POST /api/v1/preventivas
```

Payload shape:

```json
{
  "equipamento_id": 78,
  "atividade_manutencao": "Inspeção geral",
  "servico": "PRE-001",
  "sequencia": "001",
  "tipo_acompanhamento": "Dias",
  "horas_dias": "30",
  "data_ultima": "2026-08-01",
  "data_proxima": "2026-08-31",
  "responsavel": "PCM",
  "observacao": "Orientação operacional"
}
```

Backend behavior:

- validate equipment exists;
- create manual staging/source row with `origem_planilha = 'lancamento_manual'` and `origem_aba = 'preventivas'`;
- create preventive plan;
- create occurrence;
- if `data_realizada` exists, create manual execution;
- return `gera_os: false`.

Frontend behavior:

- add form block `Lançar preventiva` on `/preventivas`;
- select from official equipment list;
- show `Modo manual` badge;
- success message must explicitly say no OS was generated automatically.

## Test hygiene

When testing POST endpoints against a shared development DB, generate a unique service/description and clean it up before and after the test. Do not leave operational test rows behind.

## UI copy replacements

Replace:

- `Preventivas • módulo controlado` when it implies spreadsheet import
- `TABELA BACKLOG.xlsx • backlog real`
- `Horimetros.xlsx • read-only`
- `Origem das planilhas`
- `Ordem da planilha`

With:

- `Preventivas • lançamento manual`
- `Backlog • lançamento manual`
- `Horímetros • lançamento manual`
- `Origem do lançamento`
- `Ordem de cadastro`
