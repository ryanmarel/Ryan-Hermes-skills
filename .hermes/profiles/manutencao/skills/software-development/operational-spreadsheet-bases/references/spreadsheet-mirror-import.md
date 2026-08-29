# Spreadsheet mirror/import pattern — Horímetros session reference

This reference captures the reusable implementation pattern from creating the Horímetros base from `Horimetros.xlsx`.

## Source inspection facts from the session

- Workbook had multiple sheets.
- The source sheet used for the base was `02-010120 - Listagem do Browse`.
- Header row was row 4.
- Data rows ran from 5 through 1279.
- Imported source rows: 1,275.
- Source columns: 100.
- One duplicate header existed: `Media Padrao`; the later duplicate was preserved as `Media Padrao (2)`.

These numbers are session-specific; use them as examples, not as constants for future imports.

## Durable technique

When a workbook has many operational columns and Ryan wants “all columns” for visual analysis, avoid prematurely normalizing all columns into separate typed database fields.

Use a mirror schema:

```text
id
origem_planilha
origem_aba
linha_origem
dados JSON/JSONB
created_at
```

Add uniqueness:

```text
(origem_planilha, origem_aba, linha_origem)
```

This keeps the first iteration faithful to the spreadsheet and leaves room to create a cleaner domain model later.

## Import pattern

1. Convert spreadsheet rows to seed CSV.
2. Add lineage fields before source columns.
3. Ensure headers are unique.
4. Store all source columns in `dados`.
5. Make the import idempotent: skip import if the target table already has rows.

## API shape

List response should include source columns separately from data rows:

```json
{
  "total": 1275,
  "columns": ["Filial", "Bem", "..."],
  "items": [
    {
      "id": 1,
      "origem_planilha": "Horimetros.xlsx",
      "origem_aba": "02-010120 - Listagem do Browse",
      "linha_origem": 5,
      "dados": {
        "Bem": "3413058"
      }
    }
  ]
}
```

Useful filters:

- `q`: broad search across source values;
- likely key field such as `bem`;
- another practical lookup such as `placa` or `serie` when present.

## Frontend shape

- Use a wide table.
- Fixed lineage columns first.
- Source columns from API `columns` after that.
- Show metrics for total, displayed, source columns, total visible columns.
- Render only an initial batch and add “Mostrar mais”.

## Deploy/data safety lesson

If Ryan has made edits in the live app, do not deploy/import blindly.

Safe sequence:

1. Back up the target database.
2. Deploy/migrate/import.
3. Validate new table and counts.
4. Verify a known manual user edit still exists.

In the Horímetros session, this protected a validation note on an equipment record while adding the new imported base.
