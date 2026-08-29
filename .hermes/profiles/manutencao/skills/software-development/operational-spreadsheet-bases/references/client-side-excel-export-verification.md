# Client-side Excel export verification for spreadsheet-backed screens

Use this when adding a frontend-only export button to an operational/spreadsheet-backed screen and the browser download itself is hard to inspect from the agent runtime.

## Pattern

1. Keep the export behavior tied to the screen's data contract:
   - export the filtered API dataset, not the current visible/paginated card/table slice;
   - include current query/filter parameters when applicable;
   - use a high API `limit` only when the dataset is safely below that cap, otherwise add backend export or paginated accumulation.

2. For a dependency-light MVP export, a client-side HTML table Blob is acceptable:
   - MIME: `application/vnd.ms-excel;charset=utf-8;`
   - prepend UTF-8 BOM (`\ufeff`);
   - `.xls` filename with timestamp;
   - HTML-escape headers and cell values;
   - stringify objects, join arrays with `; `, convert booleans to human values;
   - add metadata rows such as exported date/time, active filter, exported count, API total.

3. Verify with normal project gates:
   - frontend lint;
   - frontend build/typecheck;
   - live API probe returning representative calculated fields;
   - live page render showing the export button;
   - browser click on the export button;
   - browser console with no JS errors.

4. Add a focused temporary verification script when the download artifact cannot be captured directly:
   - inspect the modified TSX/JS source for the export button text, click handler, API limit/query handling, Excel MIME/extension, and required exported fields;
   - probe the live page HTML for the button;
   - probe the live API for `total`, `items`, and at least one calculated/exported field;
   - print explicit `PASS/FAIL` lines and a final failure count;
   - remove the temporary script before finalizing.

## Minimal acceptance checklist

- Export button exists on the intended screen.
- Button calls the export function.
- Export function fetches the dataset to export, not only `visibleItems`/current page.
- Active filters/search are passed to the API/export.
- Generated file is Excel/LibreOffice friendly.
- Export columns include the operational/computed fields users expect to audit later.
- Lint/build pass.
- Live page/API/browser checks pass.
- Any ad-hoc verifier is deleted after use.
