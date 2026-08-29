# Manutenção Oficina — live Base Atual `.xlsx` value replacement

Validated pattern from changing `Posse` values in Ryan's live `Base Atual.xlsx`.

## When to use

Use when Ryan asks to replace a domain/text value directly in the live workbook that is also the app import source, for example:

```text
proprio_ou_nao_classificado -> Proprio
```

## Safe workflow

1. Backup both database and workbook before editing.
2. Confirm the workbook is not open in Excel/OneDrive. Windows may allow creating files in the folder but still refuse overwriting the workbook with: `used by another process`.
3. For simple replacements, avoid full workbook re-save when importer compatibility matters. Patch the exact shared string inside a copy of the original `.xlsx` ZIP:
   - read original backup/copy;
   - edit `xl/sharedStrings.xml` only;
   - preserve every other ZIP member unchanged;
   - replace the live workbook only after the lock is gone.
4. Reprocess through the app endpoint immediately and verify expected counters. For Manutenção Oficina equipment base, expected post-refresh counters are:
   - `linhas_brutas: 212`;
   - `equipamentos_operacionais: 190`;
   - `ignorados: 6`.
5. Validate live API values after reprocess, not just the spreadsheet file. For the `Posse` change, expected API values were `Proprio`/`alugado` and old value count `0`.

## Recovery notes

If a full `openpyxl` save produces a workbook Excel can open but the app import reads as zero rows, restore the original workbook backup and redo the edit via minimal OOXML/shared-string replacement.

If an attempted SQL restore was applied over an existing database and later inserts fail with duplicate primary keys in `importacao_historico` or other serial tables, repair PostgreSQL sequences with the generic `setval(max(id))` block from `references/xlsx-live-edit-import-safety.md`, then retry the import.
