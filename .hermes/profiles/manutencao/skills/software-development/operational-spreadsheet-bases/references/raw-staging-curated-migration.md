# RAW → STAGING → CURATED migration pattern for Ryan's maintenance bases

Use when a spreadsheet-backed operational base needs to evolve from a single wide table/read model into an auditable database architecture without breaking the current system.

## Safe sequence

1. Inspect before changing:
   - framework, ORM, migration tool, DB, routers, importers, frontend routes, export paths;
   - current tables, columns, PKs, FKs, indexes and current Alembic/version state;
   - where the current read model/base consolidada is computed.
2. Generate a diagnosis document before migrations, e.g. `docs/diagnostico_banco_atual.md`.
3. Create and validate a full DB backup before any migration/data load.
   - For PostgreSQL local Docker: create a `pg_dump -Fc` file under `backups/database/` and copy to Ryan's external backup folder when appropriate.
   - Record path, size and SHA-256.
4. Add the new architecture as an expand-only migration first. Do not remove the legacy table/read model.
5. Keep a compatibility layer: current APIs/telas/exportações must continue to use the old table/read model until the new curated model is fully adopted.
6. Run the data migration as an explicit script/service that refuses to run unless backup path, backup hash and size are provided.
7. Write `reports/migration_report.json` and docs after the migration.
8. Verify with backend tests, frontend lint/build, API probes, browser page load, and a small ad-hoc verification script.

## Tables/patterns to include

RAW:
- `importacao_arquivo`: filename, path, SHA-256, size, import user/status/error.
- `importacao_aba`: sheet/logical source, row/column counts, status.
- `importacao_linha_raw`: original row JSON, source line number, row hash.

STAGING/audit:
- Central normalizers/parsers, not repeated inline in importers.
- `valor_origem` for field-level provenance: raw value, normalized value, source file/sheet/line, rule applied, confidence, official flag.
- `inconsistencia_dado` for unresolved collisions/conflicts.
- `DuplicateDetectionService` or equivalent centralized classifier.

CURATED:
- `ativo` with internal `id` and business key `codigo_atual UNIQUE`.
- `ativo_identificador` for TAG, plate, serial, asset ID, client code, etc.
- domain tables (`fabricante`, `modelo_ativo`, `tipo_ativo`, aliases), company links, status/location history.
- empty shells for transactions (abastecimento, leitura_medidor, OS, documentos, materiais) are acceptable as expand-only groundwork if they do not break existing behavior.

## Durable implementation details

- Preserve `equipamentos` or the current source table/read model during the compatibility period.
- Partial unique index for identifiers in PostgreSQL:
  `sistema_origem + tipo_identificador + valor_normalizado` where active and non-null.
- If an identifier collides, keep the new identifier row inactive or pending and register `COLISAO_IDENTIFICADOR`; do not guess the winner.
- RAW imports should be idempotent by file hash and line hash.
- Store source CSV rows as JSON strings cast to JSON/JSONB when using SQLAlchemy text + psycopg; passing Python dicts directly to `text()` executemany can fail adaptation.
- If a migration creates tables, provide `downgrade()` that drops only the new tables in reverse dependency order. Do not downgrade by deleting legacy operational data.

## Normalizers worth centralizing

- `normalize_null(value)`: converts semantic absence markers (`''`, spaces, `-`, `--`, `N/A`, `NA`, `NÃO APLICÁVEL`, `NÃO INFORMADO`, `SEM INFORMAÇÃO`, `NULL`, `NONE`, `NULO`, `S/D`) to NULL while preserving raw value.
- `normalize_plate(value)`: remove spaces/hyphen/dots, uppercase, validate old Brazilian and Mercosul plates, do not auto-correct ambiguous O/0 or I/1.
- `normalize_tag(value)` and `normalize_serial(value)`: uppercase, remove invisible chars, collapse spaces, preserve significant hyphens and leading zeros.
- `parse_excel_date(value, workbook_date_system)` and `parse_brazilian_number(value)` should preserve raw values and generate inconsistencies for invalid data.

## UI/API

Add a quality dashboard/tela when the curated layer exists:
- total assets;
- validated/pending/conflict counts;
- completeness percentage not counting `-` as filled;
- RAW files and lines preserved;
- inconsistencies by severity/type;
- queue showing type, severity, asset/code, field, current/conflicting values and sources.

Suggested endpoints:
- `GET /api/v1/qualidade-dados/dashboard`
- `GET /api/v1/qualidade-dados/inconsistencias`
- `GET /api/v1/qualidade-dados/importacoes`

## Required docs/reports

- `docs/diagnostico_banco_atual.md`
- `docs/migracao_base_dados.md`
- `docs/modelo_dados_novo.md`
- `docs/mapeamento_planilhas.md`
- `docs/regras_normalizacao.md`
- `docs/inconsistencias_encontradas.md`
- `docs/rollback_migracao.md`
- `reports/migration_report.json`

## Acceptance checks

- Backup exists, is non-empty, and has recorded hash.
- Migration applied and can be downgraded to the previous revision without touching legacy data.
- Official consolidated asset count is preserved.
- Distinct `codigo_atual` count equals curated `ativo` count.
- RAW line count matches imported sources.
- Existing Base Consolidada and validation pages still load.
- Tests + lint + build pass.
