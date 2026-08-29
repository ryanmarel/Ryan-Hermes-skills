# Editable spreadsheet-backed bases — session pattern

This reference captures a reusable pattern from implementing an editable Horímetros base imported from an Excel workbook.

## Problem shape

The user has a spreadsheet that must become an operational base inside a web app. Requirements usually include:

- same data as the spreadsheet;
- all columns preserved;
- visual table for analysis;
- filters like an existing consolidated base;
- editing records;
- deployment without overwriting manual edits already made in the app.

## Implementation pattern

### Data modeling

For very wide sheets, use a stable wrapper table instead of creating one physical DB column per spreadsheet field:

```text
id
origem_planilha
origem_aba
linha_origem
dados JSON
created_at
```

Benefits:

- preserves all sheet columns;
- handles future column additions/removals;
- keeps source traceability;
- avoids brittle migrations for every spreadsheet layout change.

### Duplicate headers

If a sheet has duplicate column names, preserve both values by renaming later duplicates deterministically:

```text
Media Padrao
Media Padrao (2)
```

Do not silently drop or merge duplicate columns.

### API shape

Recommended endpoints:

```text
GET /api/v1/<base>
GET /api/v1/<base>/{id}
PATCH /api/v1/<base>/{id}
```

PATCH payload:

```json
{
  "dados": {
    "Modelo": "336",
    "Serie": "SP910256"
  }
}
```

PATCH rules:

- load current JSON field;
- reject keys not already present in that record;
- update only submitted keys;
- commit and return the updated record;
- treat blank values consistently as null/empty per project convention.

### UI pattern

To match a consolidated-table UX:

- load enough records for client-side analysis when volume is small/moderate;
- build dynamic columns from API `columns`;
- render a second header row with one input per column;
- store each filter as URL query param, e.g. `f_Bem=3454085`;
- compute `displayedItems` client-side from active column filters;
- show metric cards:
  - total base;
  - displayed after filters;
  - active filters;
  - spreadsheet column count;
- provide a row action button like `Editar`;
- show an edit panel/dialog with all dynamic columns;
- put priority fields first, then the remaining columns.

### Next.js App Router pitfall

If the client table component uses `useSearchParams`, wrap it in `Suspense` from the page component before running production build:

```tsx
import { Suspense } from 'react';

<Suspense fallback={<section className="card"><p>Carregando...</p></section>}>
  <SpreadsheetTable />
</Suspense>
```

Without this, `next build` may fail on prerender with a missing suspense boundary error.

## Validation pattern

### Backend tests

Cover:

- list endpoint preserves row total and column count;
- filters return expected known record;
- detail returns record by ID;
- missing ID returns 404;
- PATCH valid updates one existing field;
- PATCH invalid unknown field returns 400;
- restore original value after test if testing against persistent/local seeded data.

### Manual browser validation

Validate at least:

- page opens;
- URL filter loads, e.g. `/horimetros?f_Bem=3454085`;
- filtered count changes correctly;
- edit panel opens;
- all expected editable inputs are present;
- save updates a field;
- success message appears;
- API confirms new value;
- value is restored;
- browser console has no JS errors.

### Deployment validation

Before deploy where user has already edited data:

1. Create server-side DB backup.
2. Deploy.
3. Check containers/health.
4. Smoke-test API list and PATCH changed/restored value.
5. Verify a known user manual change still exists after deploy.

## Why this matters for Ryan's maintenance project

Ryan is consolidating workshop/PCM spreadsheet processes into a visual system. The safest approach is to preserve spreadsheet fidelity first, then add UI/validation layers. Avoid prematurely normalizing away fields that may become important during process discovery.
