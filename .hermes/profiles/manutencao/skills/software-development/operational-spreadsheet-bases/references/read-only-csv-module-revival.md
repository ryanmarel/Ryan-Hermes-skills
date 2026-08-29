# Read-only CSV module revival pattern

Use when a module's database table/router was removed or intentionally deferred, but the project still has a trustworthy generated CSV under `database/initial_data/` and Ryan asks to continue development without inventing data.

## Context pattern

Example from the maintenance project: `preventivas_programacao.csv` existed with real preventive/programming rows, while the old `preventivas_programacao` database table had been dropped by a later migration. Recreating the table immediately would have been a schema decision; the safer MVP was a read-only CSV-backed API and UI.

## Workflow

1. Inspect current schema/migrations before assuming the table exists.
2. If the table was intentionally removed/deferred, do not silently recreate it just to make a screen work.
3. Read the CSV directly for a preview/analysis module:
   - preserve original headers;
   - preserve source lineage columns such as `origem_planilha`, `origem_aba`, `linha_origem`;
   - add only clearly calculated presentation fields, e.g. `status_calculado`, while keeping raw fields visible/exportable later.
4. Expose a read-only endpoint such as `GET /api/v1/<modulo>` that returns:
   - `total` filtered;
   - `columns` from the CSV;
   - `summary` from the full source;
   - paginated `items`.
5. Add practical filters over the CSV values:
   - broad `q` search;
   - source workbook/sheet filters;
   - simple calculated-status filters when defensible from existing columns.
6. Build the frontend as an operational preview:
   - state in the UI that the source is read-only planilha/CSV;
   - show metrics from real rows only;
   - avoid write actions, OS creation, scheduling, or database mutations until the process/data model is approved;
   - use tables/cards inspired by reference products but with Ryan's sheet labels and data.
7. Verify the route with:
   - focused backend test for row counts, headers, filter behavior and invalid pagination;
   - full backend tests;
   - frontend lint/build and build route list containing the new page;
   - live API probe through the running app proxy;
   - browser QA for filtering and console errors;
   - optional disposable `/tmp/hermes-verify-*` script that removes itself after PASS/FAIL output.
8. Document in Obsidian with: source CSV path, row/source counts, non-actions (no DB write, no generated OS), routes, validation commands and next migration decision.

## Pitfalls

- A router file can exist while the table no longer exists; include the router only after changing it away from DB-table dependency or restoring the table deliberately.
- Do not use a read-only preview as proof that the official database module exists.
- Do not convert placeholder values like `-` into real overdue counts; distinguish numeric negatives from nonnumeric placeholders.
- If a running backend returns 404 after code changes, restart the backend before judging the live API.
