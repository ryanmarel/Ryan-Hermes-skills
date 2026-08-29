# Separated spreadsheet pages pattern

Use when a generic multi-workbook spreadsheet base works technically, but the user wants each planilha/aba separated in the UI.

## Core lesson

Do not duplicate the backend per spreadsheet just to satisfy “separate pages”. Keep the JSON-backed generic table/API, then separate the UX:

- `/planilhas` becomes an index of cards grouped by workbook/file.
- Each sheet/aba gets its own link.
- Each individual link opens the same reusable table component in fixed-source mode.
- Filters remain in the URL for the individual route.
- Editing continues to call the generic PATCH endpoint.

## Recommended frontend shape

```text
frontend/app/planilhas/page.tsx                  # index page
frontend/app/planilhas/spreadsheets-index.tsx    # cards grouped by file
frontend/app/planilhas/[slug]/page.tsx           # individual sheet page
frontend/app/planilhas/spreadsheet-slugs.ts      # deterministic slug helper
frontend/app/planilhas/spreadsheets-table.tsx    # reusable table
```

`spreadsheets-table.tsx` should support two modes:

```ts
type SpreadsheetsTableProps = {
  sourceSlug?: string;
  showSourceSelector?: boolean;
};
```

- Aggregated/selector mode: `showSourceSelector=true`, useful for exploration.
- Separated mode: `sourceSlug=<slug>`, `showSourceSelector=false`, show a banner with `origem_planilha`, `origem_aba`, row count and column count.

## Slug rules

Create deterministic slugs from workbook + sheet:

- normalize accents;
- lowercase;
- remove `.xlsx`;
- replace non-alphanumerics with `-`;
- join workbook and sheet with `--`.

Example:

```text
abast.xlsx / Horas -> /planilhas/abast--horas
sample-latest.xlsx / OIL -> /planilhas/sample-latest--oil
```

## Verification checklist

- `/planilhas` renders cards grouped by workbook.
- Number of distinct workbook cards matches the API source count grouped by `origem_planilha`.
- Number of sheet links matches source rows from `/api/v1/planilhas/fontes`.
- A known individual route opens without the selector.
- The banner shows only the fixed source.
- URL filter works on the individual route, e.g. `/planilhas/abast--horas?f_Eqpto=Z120351`.
- Edit panel opens and still uses the generic PATCH endpoint.
- Build output includes `/planilhas/[slug]`.

## Ad-hoc verification note

A useful temporary verification script checks:

- changed files exist;
- index component contains card/link markers;
- dynamic route passes `sourceSlug` and hides selector;
- reusable table resolves `spreadsheetSlug(source) === sourceSlug`;
- API `/planilhas/fontes` still returns expected source counts;
- known filtered API query still returns expected records;
- SSR smoke for `/planilhas` and one `/planilhas/[slug]` route.

Report this as ad-hoc, not as the canonical test suite, and remove `/tmp/hermes-verify-*.py` afterwards.
