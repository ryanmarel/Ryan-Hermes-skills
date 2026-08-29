# Equipment TAG source-of-truth audit pattern

Use when Ryan provides a new official equipment spreadsheet such as `TAGS.xlsx` and asks to compare it against the maintenance system without applying changes yet.

## Key lesson

A small official TAG/code workbook may be the source of truth for identifiers, but not for the full equipment cadastro. Do not treat absence of type, brand, model, plate, serial, company, or location columns as permission to wipe those fields from the system.

## Workflow

1. Read the workbook directly and list all sheets.
2. Detect the cadastral sheet by row count and header meaning, not only by sheet name.
3. Infer each column by:
   - header text;
   - value patterns;
   - coverage overlap against DB/API fields;
   - examples from both sides;
   - semantic meaning.
4. Compare against both read models when available:
   - physical/current equipment API or table;
   - official Base Consolidada/read model.
5. Build matching by multiple identifiers, never one field only:
   - código atual/principal/operacional;
   - TAG/tag operacional/tag sugerida;
   - CBM/GRM;
   - placa;
   - série;
   - asset ID;
   - código cliente;
   - bem/equipamento/frota.
6. Use normalized equality first, then fuzzy similarity only as fallback. Penalize ambiguous candidates.
7. Classify rows into the user's requested buckets:
   - `CORRESPONDÊNCIA_EXATA`
   - `CORRESPONDÊNCIA_NORMALIZADA`
   - `PROVÁVEL_CORRESPONDÊNCIA`
   - `DIVERGÊNCIA_CADASTRAL`
   - `IDENTIFICADOR_CONFLITANTE`
   - `SOMENTE_NO_EXCEL`
   - `SOMENTE_NO_BANCO`
   - `DUPLICIDADE`
   - `NECESSITA_REVISÃO_MANUAL`
8. Generate a sync preview only. Do not write to the DB until Ryan confirms.

## Important pitfall from TAGS.xlsx

`TAGS.xlsx` had only three columns:

- `TAG GRM`
- `TAG CBM`
- `TAG PROTHEUS`

The durable interpretation was:

- `TAG GRM` -> operational TAG fields (`tag_operacional`, `tag`, `tag_sugerida`).
- `TAG CBM` -> despite the name, values behaved mostly like operational/current codes; compare with `codigo_atual`, `codigo_principal`, `codigo_operacional`, `chave_ativo`, `bem`, `frota`, and only secondarily `cbm_grm`.
- `TAG PROTHEUS` -> official/Protheus-style code; compare with `codigo_atual`, `codigo_principal`, `codigo_operacional`, `chave_ativo`, `bem`, `frota`.

Because initial phase does not integrate directly with Protheus, use `TAG PROTHEUS` only as a cadastral identifier, not as an ERP integration key.

## Required report set

For this class of audit, create at minimum:

- `docs/auditoria_tags.md`
- `docs/mapeamento_campos.md`
- `docs/divergencias_encontradas.md`
- `docs/plano_sincronizacao.md`
- `reports/comparacao_tags.json`
- `reports/divergencias.csv`
- `reports/campos_equivalentes.csv`

Useful extras:

- `reports/comparacao_tags_matches.csv`
- `reports/tags_somente_no_banco.csv`
- `reports/tags_duplicidades_excel.csv`

## Sync-plan safety

Recommended action labels:

- high-confidence non-conflicting field differences: `atualizar_banco_com_valor_do_excel_apos_confirmacao`;
- conflicting identifiers, low confidence, only-in-bank, or only-in-Excel: `revisar_manual_antes_de_alterar`.

Never label `IDENTIFICADOR_CONFLITANTE` rows as auto-update candidates even when individual field equality produced a high score.

## Verification

Before reporting completion, run an ad-hoc verification that checks:

- every mandatory docs/report file exists and is non-empty;
- JSON summary totals match CSV row counts;
- conflicts are not marked for automatic update;
- DB counts are unchanged from the pre-audit state when the task is explicitly read-only.
