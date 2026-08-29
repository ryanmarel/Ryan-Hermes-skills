# Live `.xlsx` edit/import safety pattern

Use when a live Excel workbook is both user-facing and the source for an operational app import.

## Validated lesson

For simple global value replacements in an existing `.xlsx` (for example changing a domain value such as `proprio_ou_nao_classificado` to `Proprio`), re-saving the workbook with a library can change internal relationship paths or workbook structure enough to break a custom importer, even when Excel can still open the file.

Safer pattern:

1. Backup the original workbook and database first.
2. Prefer a minimal package edit for simple text values:
   - open the `.xlsx` as a ZIP;
   - replace the exact shared string in `xl/sharedStrings.xml` in a copy of the original workbook;
   - preserve all other ZIP entries unchanged.
3. Replace the live workbook only after confirming the source file is not locked by Excel/OneDrive.
4. Validate the edited workbook with the application import/reprocess path, not only with a spreadsheet reader.
5. Check expected counters immediately:
   - raw rows;
   - imported/operational records;
   - ignored records;
   - source SHA256.
6. If the import unexpectedly removes records, treat it as an incident:
   - restore/reprocess from the last known-good source/backup;
   - correct PostgreSQL sequences with `setval` if a SQL restore was applied over an existing database;
   - rerun the import and verify expected counts before doing any further UI work.

## PostgreSQL sequence repair after restore-over-existing

If a `pg_dump` was accidentally applied over an existing database and inserts start failing with duplicate `id` values, repair serial sequences before retrying the import:

```sql
DO $$
DECLARE r record;
DECLARE max_id bigint;
BEGIN
  FOR r IN
    SELECT table_schema, table_name, column_name,
           pg_get_serial_sequence(format('%I.%I', table_schema, table_name), column_name) AS seq_name
    FROM information_schema.columns
    WHERE table_schema = 'public' AND column_name = 'id'
  LOOP
    IF r.seq_name IS NOT NULL THEN
      EXECUTE format('SELECT COALESCE(MAX(%I), 0) FROM %I.%I', r.column_name, r.table_schema, r.table_name) INTO max_id;
      EXECUTE format('SELECT setval(%L, %s, true)', r.seq_name, GREATEST(max_id, 1));
    END IF;
  END LOOP;
END $$;
```

Do not treat this as a normal restore method; prefer clean database restore when possible. This is a recovery step for an already-live inconsistent state.
