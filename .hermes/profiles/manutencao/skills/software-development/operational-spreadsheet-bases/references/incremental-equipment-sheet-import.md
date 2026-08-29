# Incremental equipment sheet import into an existing system base

Use this reference when Ryan asks to add equipment from one sheet/aba of a workbook that overlaps with the current equipment seed/live database.

## Pattern

1. Inspect the target sheet and count source rows/columns.
2. Compare the sheet against the existing seed/live base by stable equipment key (`chave_ativo`/TAG/código) before appending.
3. Split rows into:
   - new equipment to insert;
   - existing equipment whose lineage/source must be updated;
   - ambiguous collisions needing review.
4. Do not discard overlapped rows silently. If an equipment already exists, append the new sheet origin to `origem_arquivos`/`origem_abas` and update source count when those fields exist.
5. For new rows, preserve the sheet lineage, keep Protheus-like fields as identifiers only, and do not imply ERP integration.
6. Back up the database and current seed before writing.
7. Apply both persistent seed changes and live DB changes when the user asks to “adicionar ao sistema”, not just a generated CSV.
8. Update tests/counts to match the new base.
9. Verify with:
   - seed row count;
   - live API total;
   - count of rows/origins from the imported sheet;
   - representative examples for new rows and existing rows with appended lineage;
   - Base Consolidada duplicate operational TAG count;
   - backend tests and frontend build when applicable;
   - browser search for at least one imported example.

## Pitfalls

- The broad `q` search endpoint may search identifiers/model/description but not lineage fields such as `origem_arquivos`. Do not write tests like `q=Base UTM` unless the endpoint explicitly searches origin fields. Fetch a bounded full list and filter returned items by lineage in the test, or add a real origin filter to the API.
- A sheet can contain records already present from a different aba. Treat that as evidence/lineage enrichment, not as a duplicate insert.
- If the sheet uses current operational tags that are later normalized by API rules, verify both the stored source tag and the computed `tag_operacional`.

## Example acceptance evidence shape

```text
source sheet rows: 12
seed before/after: 187 -> 196
new inserted: 9
existing lineage updated: 3
live API total: 196
Base Consolidada total: 195
duplicate operational tags: 0
backend tests: pass
frontend build: pass
browser example: imported TAG searchable, no JS errors
```
