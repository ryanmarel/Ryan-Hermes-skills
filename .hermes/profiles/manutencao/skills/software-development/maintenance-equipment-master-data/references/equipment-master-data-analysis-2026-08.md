# Worked analysis: equipment master data restructure

## Source-sheet facts to verify first

For a workbook that contains an EMS relation, owned equipment, rented equipment and catalogs, record the actual header row and non-empty records before mapping. Typical separation:

| Sheet role | Meaning in the system | Do not model as |
|---|---|---|
| EMS relation | Worksite membership/history | A duplicate equipment table |
| Owned equipment | Ownership/modality source | A standalone master copy |
| Rented equipment | Ownership/modality source | A standalone master copy |
| Catalogs | Companies/types/manufacturers/models | Free text on every form |

## Safe mapping pattern

| Spreadsheet concept | Master target | Transformation |
|---|---|---|
| Equipment code / client code / external code | identifier records | Preserve original + normalized value + source |
| Brand, type, model, company | normalized catalogs plus compatible master value | Upsert only after semantic normalization; never blank good master data |
| Worksite mobilization/demobilization dates | worksite link/history | Keep demobilized links; do not delete from history |
| Sheet/source file | import audit | Store file hash, sheet, row and transformation decision |

## Review signals

Stop implementation for validation when any of these occur:

- configured file path, mounted file hash and latest import hash differ;
- one identifier matches one master record while another points to a different record;
- spreadsheet headers drift from required source structure;
- a change would turn a single equipment relation into copied equipment data.

## Minimal acceptance tests

1. Re-importing an unchanged workbook produces zero inserts and zero updates.
2. A blank incoming brand/model/serial/plate does not erase an existing value.
3. A linked equipment edited in the master view is immediately different in the worksite view without a copy operation.
4. A demobilized equipment remains queryable in worksite history.
5. A conflicting identifier creates a review record instead of a merge.
