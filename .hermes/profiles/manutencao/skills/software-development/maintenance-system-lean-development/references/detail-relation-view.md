# Detail-relation view from master equipment data

Use this pattern when a spreadsheet has a detail/relationship sheet such as `RELAÇÃO EMS` or `RELAÇÃO APOIO`, while CBM and Alugados are the master sheets.

## Data model

Keep one `Equipment` master record. During import:

- `MASTER_SHEETS`: `BASE ALUGADOS`, `EQUIPTOS CBM`;
- `DETAIL_SHEETS`: `RELAÇÃO EMS`, `RELAÇÃO APOIO`;
- merge records by stable identifiers (`chave_ativo`, `codigo_principal`, `codigo_cliente`);
- let detail-sheet fields enrich the master record rather than create a second table;
- persist `origem_aba`/`origem_arquivos` so the view can filter its relation.

A detail record should preserve grouped JSON data (`cadastro_dados`, `mobilizacao_dados`, `desmobilizacao_dados`, `gestao_documentos_dados`) and merge non-empty values into the master.

## Frontend pattern

Reuse the existing relation/list component with props such as:

```tsx
<RelacaoEquipamentos
  title="Relação Apoio"
  sourceSheet="RELAÇÃO APOIO"
  basePath="/equipamentos/apoio"
/>
```

The shared component should call the general equipment read endpoint with `origem_aba=RELAÇÃO APOIO`; use the EMS-specific endpoint only for the EMS relation when that endpoint adds worksite-link behavior.

Add the route to the real sidebar source (`app/components/app-shell.tsx`), update `titleFor`, `breadcrumbFor`, and clean-list handling, and add a navigation test.

For custom exports, pass the same `origemAba` filter to the export dialog; otherwise the dialog can export the full master base instead of the visible relation.

## Verification

Before claiming completion:

1. Run the real workbook analyzer in the backend container and verify the detail sheet appears in `abas.usadas` and has non-zero `sheet_counts`/`included_counts`.
2. Verify the frontend route returns HTTP 200.
3. Run targeted ESLint and `npm run build`.
4. Confirm the relation uses the master read model and no new CBM/Alugados/Apoio table was created.

This is a view/materialization concern, not a reason to duplicate the equipment master.
