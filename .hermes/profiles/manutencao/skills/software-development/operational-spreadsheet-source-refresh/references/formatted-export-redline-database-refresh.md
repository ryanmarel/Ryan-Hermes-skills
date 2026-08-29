# Refresh from an edited formatted export

Use this pattern when Ryan edits an exported `.xls`/`.xlsx`, changes cell values, and marks full rows or columns in red to express removals.

## Interpretation and inspection

1. Hash the original workbook immediately before analysis and again immediately before applying changes.
2. Preserve formatting during inspection. For legacy binary `.xls`, `xlrd.open_workbook(path, formatting_info=True)` exposes each cell XF/font and the workbook colour map.
3. Detect red conservatively from RGB, then classify formatting by coverage:
   - a row is a deletion candidate only when every cell in the used range is red;
   - a column is a UI/export removal candidate only when every cell, including its header, is red;
   - isolated red cells require separate interpretation and must not be promoted to whole-row/column deletion.
4. Extract stable identifiers from red rows (database ID plus business key/TAG). Check every foreign-key dependency before deletion.
5. Compare every non-red exported field to the live API/read model. Normalize numeric Excel cells before comparison (`4130001.0` versus `4130001`). Produce exact changed-field counts before writing.

## Safe application

1. Create and validate a `pg_dump` backup first; record path, size, SHA256, and confirm `pg_restore --list` can read it.
2. Apply bulk updates and deletions in one transaction with assertions for expected source IDs and affected-row counts.
3. Prefer logical deletion for normal product workflows. A one-off physical deletion is acceptable only when explicitly approved, dependency checks are zero, and a verified backup exists.
4. Do not physically drop database columns merely because exported columns are red when those columns are computed, constrained, or required internally. Confirm whether Ryan means hide from UI/export versus erase data/schema.

## Durability against source reprocessing

A direct database patch is incomplete when a source reprocess can recreate deleted rows or overwrite corrections.

After applying the database change:

1. Identify every automatic/manual reprocess path and tests that invoke it.
2. Encode approved deletions as durable business-key exclusions (tombstones/allowlist rules), not transient database IDs.
3. Encode corrected value normalization in the importer (for example canonical company aliases), not only in a one-time SQL update.
4. Add tests that run the real reprocess endpoint and prove:
   - deleted business keys remain absent;
   - corrected values remain canonical;
   - source summary/import-history counts match the new operational total.
5. Run the complete test suite before final verification. Tests themselves may invoke reprocessing and mutate a shared development database.
6. After all tests, repeat the spreadsheet-to-live-API comparison and direct DB checks. Final verification must happen after the last mutating test, not before it.

## UI/export removal verification

When full red columns are approved for removal from the product surface:

- drive export through the real browser flow;
- inspect the downloaded file and assert every forbidden header is absent;
- inspect detail/edit screens for corresponding visible labels;
- keep internally required fields available to backend rules;
- run lint, production build, and browser QA.

## Audit deliverables

Save beside the live workbook:

- verified pre-change database backup under `backups-sistema`;
- a Markdown report with source hash, red rows/columns, update/delete counts, backup hash, final DB/API counts, and test evidence.
