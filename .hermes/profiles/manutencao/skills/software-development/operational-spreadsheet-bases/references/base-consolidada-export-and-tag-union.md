# Base Consolidada: Excel export and repeated TAG union

Use this reference when working on spreadsheet-style operational bases in Ryan's maintenance system.

## Excel export button pattern

For Base Consolidada-like screens that already load the working dataset client-side:

- Export the filtered dataset (`displayedItems` or equivalent), not the visible/page-limited subset (`visibleItems`).
- Generate a simple Excel-compatible `.xls` file from an HTML table Blob when the MVP does not require a server-side writer.
- Use MIME `application/vnd.ms-excel;charset=utf-8;` and prepend UTF-8 BOM (`\ufeff`) so Excel/LibreOffice preserve accents.
- Escape HTML for every header/cell value.
- Include top metadata rows:
  - base name;
  - export timestamp;
  - exported record count;
  - active quick filter when present.
- Create an `<a>` element, set `download`, click it, then revoke the ObjectURL.

Focused verification ideas:

- Assert the button text exists and `onClick` calls the export function.
- Assert the export function maps over `displayedItems` and not `visibleItems`.
- Assert `.xls` filename, Excel MIME, UTF-8 BOM, ObjectURL creation/revoke, and HTML escaping are present.

## Repeated operational TAG union pattern

When the official Base Consolidada has repeated TAGs, avoid only hiding duplicates in the frontend. Implement a deterministic read-model consolidation on the official Base Consolidada API unless Ryan explicitly requests a physical data rewrite.

### Diagnosis query/output to collect

Measure before changing:

- total rows returned by `base_consolidada=true`;
- number of rows with filled operational TAG;
- number of duplicated TAG values;
- total records inside duplicated TAG groups;
- representative examples with ID, chave/código, equipment/model, and source files.

### Canonical row selection

For each operational TAG group, choose the canonical row using stable priority:

1. validation status `validado` first;
2. highest confidence score;
3. most populated fields;
4. lowest ID/stable key as tie-breaker.

### Field merge behavior

- Keep original DB rows intact for traceability.
- Return one official row per TAG in the Base Consolidada response.
- Merge audit/source fields, especially `origem_arquivos`, confidence/motive text, and existing validation notes.
- Preserve conflicts and source lineage in a detail/audit field such as `observacao_validacao` using markers like:
  - `tag_consolidada=EH-057`;
  - `registros_unidos=4`;
  - `ids_unidos=...`;
  - `chaves_unidas=...`;
  - `campo=valor A | valor B` for important differing fields.

### Regression/ad-hoc verification

Add tests or focused scripts that assert:

- no duplicate operational TAGs remain in `/api/v1/equipamentos?base_consolidada=true&limit=5000`;
- expected total dropped by the duplicate surplus;
- known examples appear once;
- known examples carry `tag_consolidada=<TAG>` and `registros_unidos=<N>` in the audit note;
- browser UI metrics match the API total.

Example validation output from the session that produced this pattern:

```text
Before: total 1912, duplicated TAGs 99, records in duplicate TAG groups 203
After: total 1808, filled TAGs 249, duplicated TAGs 0
Examples: EH-057 -> 1 row from 4, EH-103 -> 1 row from 3, MN-1201 -> 1 row from 3, CA-01 -> 1 row from 2
```
