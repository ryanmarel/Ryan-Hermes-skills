---
name: operational-spreadsheet-source-refresh
description: Use when refreshing apps from live Excel/CSV sources.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [spreadsheet, excel, data-import, operational-system, maintenance, validation]
---

# Operational Spreadsheet Source Refresh

## When to Use

Use this skill when Ryan asks to analyze, validate, import, reimport, or refresh an operational system from spreadsheets that people are actively using, especially Excel workbooks in OneDrive/SharePoint or local folders.

## Core principles

1. Treat the live spreadsheet as the operational source when Ryan confirms it is already being used by the team.
2. Do not import summary/aggregate tabs as operational records unless Ryan explicitly says they are the source.
3. Re-read the original workbook/file immediately before import; do not reuse stale CSV/JSON created earlier in the session.
4. Preserve IDs and relationships where possible by matching existing records on stable business keys before inserting new rows.
5. Create a backup before changing the database.
6. Report raw row count, unique operational records, duplicates merged, inserted/updated/deleted counts, and exact source hash.
7. Verify with database counts, API responses, frontend smoke tests, and visual QA before saying the refresh is complete.

## Workflow

1. Locate and verify source file:
   - translate Windows path to `/mnt/c/...` under WSL;
   - confirm existence, size, and readability;
   - compute SHA256 right before import.
2. Inspect workbook structure:
   - list sheets;
   - identify tabs to use and tabs to exclude;
   - print/count headers for each included tab;
   - count rows per included tab.
3. Normalize fields:
   - map header variants to the app's model;
   - preserve original row source: workbook, sheet, line;
   - preserve raw row data when useful for traceability.
4. De-duplicate deliberately:
   - compute raw rows vs unique records;
   - merge by a confirmed operational key such as TAG/chave, not by row number;
   - preserve source notes for merged duplicates.
5. Backup database:
   - `pg_dump` before destructive or broad update operations;
   - record backup path, size, and SHA256;
   - for Ryan's Manutenção Oficina project, when he asks for system/project backups, place database/code backups under `Sis. Manutenção/backups-sistema` beside the live workbook unless he gives a different destination.
6. Import/update:
   - update existing rows by business key or tag;
   - insert only genuinely new records;
   - delete/ignore obsolete rows only when that is the agreed behavior;
   - never reintroduce old legacy sources that the user excluded.
7. Validate:
   - DB counts and source markers;
   - changed API endpoints;
   - frontend build/lint;
   - backend tests;
   - Playwright/visual smoke test where UI is affected.
8. Clean up temporary artifacts:
   - remove temp JSON/import scripts after use;
   - keep docs and SQL backups.

## Pitfalls

- OneDrive/Excel can resave or sync a workbook mid-session. If the file hash changes between analysis and import, report the hash actually used for import and validate the final current hash.
- When editing a live `.xlsx` that the app imports, prefer the least-structural change that preserves workbook internals. For simple text replacements in existing cells, editing `xl/sharedStrings.xml` in a copy of the original workbook can preserve sheet relationship paths and importer compatibility better than re-saving the full workbook with a library. Always validate the edited workbook by running the app's actual reprocess/import endpoint and checking expected row counts before declaring success.
- If a reprocess/import unexpectedly removes most or all operational records, treat it as a live data incident: stop UI work, restore/reprocess from the last known-good source/backup, fix database sequences if a SQL restore was attempted, and verify the expected operational count before finalizing.
- Stable total count does not mean no data changed. A refresh can update every row while staying at the same count.
- Summary tabs often look more complete but may be derived/legacy; follow Ryan's explicit source-tab decision.
- Avoid making fake operational KPIs from spreadsheet availability alone. A source sheet gives records, not necessarily valid metrics.
- Do not let temporary import JSON become the system's new source of truth.

## Manutenção Oficina reference

For the project-specific Base Atual pattern, see `references/base-atual-manutencao-oficina.md`.

For a validated pattern on editing live `.xlsx` source files without breaking importer compatibility, see `references/xlsx-live-edit-import-safety.md`.

For the specific Manutenção Oficina `Posse` value-replacement workflow (`proprio_ou_nao_classificado` → `Proprio`) with OneDrive lock handling and import counters, see `references/base-atual-posse-value-replacement.md`.
