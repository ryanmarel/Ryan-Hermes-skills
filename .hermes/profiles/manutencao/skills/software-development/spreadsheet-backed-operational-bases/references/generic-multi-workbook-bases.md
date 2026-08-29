# Generic multi-workbook spreadsheet base pattern

Use this reference when Ryan asks to apply the Horímetros/Base Consilidada style to many spreadsheets at once.

## Durable pattern

1. Map every `.xlsx` first:
   - file name;
   - sheet/aba;
   - detected header row;
   - row count after header;
   - source column count;
   - first headers for sanity checking.
2. For many unrelated spreadsheets/abas, prefer a **generic mirror table** instead of one SQL table per workbook:
   - `id`;
   - `origem_planilha`;
   - `origem_aba`;
   - `linha_origem`;
   - `cabecalhos` JSON;
   - `dados` JSON;
   - `created_at`;
   - unique constraint on `(origem_planilha, origem_aba, linha_origem)`.
3. Generate one consolidated CSV under `database/initial_data/` with:
   - `origem_planilha`;
   - `origem_aba`;
   - `linha_origem`;
   - `cabecalhos_json`;
   - `dados_json`.
4. Keep values as text unless the user explicitly asks for typed normalization. This preserves equipment codes, zero padding, date serials, and spreadsheet quirks.
5. Preserve duplicate headers deterministically with suffixes: `Header`, `Header (2)`, `Header (3)`.
6. Make the importer idempotent: if the generic table already contains data, return `0` and do not overwrite app-side edits.

## XLSX extraction fallback

If `openpyxl`/`pandas` is unavailable or too heavy, `.xlsx` can be read directly as ZIP/XML:

- `xl/workbook.xml` lists sheets;
- `xl/_rels/workbook.xml.rels` maps sheet relationship IDs to `xl/worksheets/sheetN.xml`;
- `xl/sharedStrings.xml` holds shared strings;
- worksheet rows live under `sheetData/row/c`;
- cell refs like `AA12` can be converted to a column index by base-26 letters.

This is useful for extraction/import scripts that must run in minimal environments. Do not record it as “openpyxl does not work”; use it as a fallback.

## API shape

Recommended endpoints:

```text
GET /api/v1/planilhas/fontes
GET /api/v1/planilhas?origem_planilha=<file>&origem_aba=<sheet>&limit=100&f_<Column>=value
GET /api/v1/planilhas/{id}
PATCH /api/v1/planilhas/{id}
```

List responses should return:

```json
{
  "total": 104,
  "columns": ["Eqpto", "Data", "Acum", "Dia"],
  "items": []
}
```

PATCH should:

- accept partial `dados` changes;
- update only existing JSON keys;
- return HTTP 400 for unknown columns;
- preserve lineage fields.

## Frontend shape

For Next.js/App Router operational screens:

- add a single `/planilhas` page for many sources;
- add a planilha/aba `<select>`;
- persist selected source using query params, e.g. `p=<file>&a=<sheet>`;
- persist per-column filters as `f_<column>=value`;
- render fixed lineage columns first, then dynamic source columns from API;
- include metrics: total filtered, displayed rows, active filters, total imported;
- limit initial rows and add “Mostrar mais 100” to avoid browser freezes;
- use a dynamic edit panel generated from `columns`;
- send only changed fields in PATCH;
- wrap client components using `useSearchParams` in `Suspense` so production build passes.

## Verification pattern

Minimum evidence before delivery:

- backend tests for source listing, filtered listing, detail, PATCH valid, PATCH invalid, and restore;
- frontend lint and build;
- full project test script if available;
- browser validation of `/planilhas?p=<file>&a=<sheet>&f_<column>=value`;
- edit a safe field temporarily, verify API/UI changed, then restore;
- if deploying, create DB backup first and verify at least one known manual edit survived.

For large import/UI changes, create a temporary ad-hoc script `/tmp/hermes-verify-*.py` that checks:

- changed files exist;
- CSV row/source counts;
- API `/fontes` totals;
- filtered list count and preserved columns;
- PATCH valid changes and restore;
- PATCH invalid column returns 400.

Report it as an ad-hoc verification, not a replacement for canonical tests.
