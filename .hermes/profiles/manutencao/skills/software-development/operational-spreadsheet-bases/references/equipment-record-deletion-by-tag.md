# Equipment record deletion by operational TAG

Use this reference when Ryan asks to exclude/delete equipment records from the operational/base-consolidada database by TAG.

## Pattern from the DSC deletion session

Ryan asked to delete these TAGs from the equipment database: `DSC-038`, `DSC-223`, `DSC-826`, `DSC-268`, `DSC-284`, `DSC-353`, `DSC-354`, `DSC-381`, `DSC-388`, `DSC-431`, `DSC-432`, `DSC-441`, `DSC-452`, `DSC-453`, `DSC-455`, `DSC-456`, `DSC-267`, `DSC-387`, `DSC-161`, `DSC-519`.

Durable workflow:

1. Resolve target TAGs through the same official display logic used by the Base Consolidada:
   - `tag_operacional`, falling back to `tag_sugerida` or raw `tag`.
   - Do not rely only on raw DB `tag`; calculated TAG rules may have changed.
2. Measure before deleting:
   - current Base Consolidada total;
   - requested TAG count;
   - found/missing TAGs;
   - record IDs/chaves/códigos/tipo for every match.
3. Create a PostgreSQL backup before deleting.
   - Example path pattern: `/home/ryan/backups/manutencao-oficina/pre-delete-<topic>-YYYYMMDD_HHMMSS.sql.gz`.
   - Validate with `gzip -t` and `stat`.
4. If the app uses seed/import CSV data, also copy the seed file before editing it.
   - Example: `database/initial_data/ativos_candidatos_mvp.csv.pre-delete-<topic>-YYYYMMDD_HHMMSS.bak`.
5. Delete the matched `Equipment` rows in one checked transaction:
   - abort if any requested TAG is missing, unless Ryan explicitly accepts partial deletion;
   - abort if the count does not match the requested number;
   - print each deleted ID/TAG/chave/código/tipo;
   - commit only after the full target set is confirmed.
6. Remove the same records from the seed CSV so a future empty-database import does not bring them back.
7. Update regression tests/counts affected by the deletion:
   - raw equipment total;
   - Base Consolidada total;
   - explicit absence of the deleted TAGs.
8. Verify at three levels:
   - focused/live API check: deleted TAGs absent, total changed, duplicate TAG count remains zero;
   - CSV check: removed keys absent and row count expected;
   - test suite or relevant backend tests.
9. Browser-check one deleted TAG filter in Base Consolidada:
   - total updated;
   - filtered count is `0`;
   - no new JS console errors.
10. Document in Obsidian:
   - requested TAG list;
   - matched IDs/chaves;
   - DB backup path;
   - seed CSV backup path;
   - API/CSV/test/browser verification output.

## Pitfalls

- Deleting from the live DB only is not enough when `import_equipments_if_empty` can recreate records from `database/initial_data/ativos_candidatos_mvp.csv`.
- Some supporting tables may not exist in the current database after module removals. Do not let an auxiliary-table probe block the main deletion; handle missing auxiliary tables gracefully.
- Treat user wording like "exclua da base de dados" as destructive but explicit for the listed records. Still make backups and measured checks first.
