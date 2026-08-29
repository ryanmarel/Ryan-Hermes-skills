# PCM/CMMS Phase 1 Audit Pattern

Use when Ryan asks to evolve the maintenance/officina system into a broader PCM/CMMS platform but explicitly says to start with Phase 1/auditoria and not implement modules yet.

## Scope discipline

- Do not create a new project.
- Do not create frontend screens.
- Do not create migrations or modify schema.
- Do not write to Protheus.
- Treat this phase as read-only audit + documentation, except for writing docs/reports and Obsidian notes.

## Safety gate

Before inspecting or planning database changes:

1. Identify the current Alembic migration from the live DB.
2. Generate a PostgreSQL backup.
3. Calculate SHA-256.
4. Record database name, backup path, size, timestamp, and hash in the diagnostic docs.
5. Stop if backup fails.

## Audit targets

Project:
- backend models, schemas, routers, services/importers, migrations, tests;
- frontend routes/components/styles/dashboard/detail pages;
- Docker/compose/runtime services.

Database:
- Alembic version;
- table inventory;
- real row counts with `count(*)`;
- information_schema columns;
- existing RAW/STAGING/CURATED/provenance/inconsistency structures.

Important pitfall: `pg_stat_user_tables.n_live_tup` can report stale/zero estimates even when rows exist. For a Phase 1 diagnostic, always verify with `count(*)` before documenting that a table is empty.

Planilhas:
- inspect every relevant workbook and every sheet;
- identify header row, rows, columns, fields, duplicate headers, inferred types, likely key, equipment-related fields, destination module, transformation and validation notes;
- classify sheets as transactional vs summary when possible;
- do not import summary sheets as individual events.

If Python packages like `openpyxl`/`pandas` are unavailable, use a dependency-free XLSX ZIP/XML reader for structural audit: parse `xl/workbook.xml`, workbook rels, sharedStrings, and worksheet XML. This is sufficient for headers, row counts, sample values, and type inference without installing packages.

## Required docs for this class of audit

Create/update these under the repository `docs/`:

- `diagnostico_tecnico_atual.md`
- `mapeamento_processos_planilhas.md`
- `mapeamento_campos_planilhas.md`
- `modelo_dados_proposto.md`
- `fluxos_pcm.md`
- `dicionario_indicadores.md`
- `plano_de_migracao.md`
- `plano_de_rollback.md`
- `riscos_e_dependencias.md`

Create machine-readable support reports under `reports/fase1_auditoria/`, at minimum:

- `inventario_planilhas.csv`
- `inventario_planilhas.json`

## Modeling direction to preserve

- Equipment is the central entity; all operational data should resolve to `equipamento_id` before curated insertion.
- Architecture should remain RAW → STAGING → CURATED.
- RAW preserves original values and row/file hashes.
- STAGING normalizes, classifies identifiers, calculates confidence, detects duplicates/conflicts, and records inconsistencies.
- CURATED only stores approved/validated or sufficiently trusted operational records with provenance.
- Keep legacy/read-model compatibility while expanding; do not break existing equipment screens/APIs.

## Verification

Minimum verification before reporting done:

- backup exists and SHA-256 printed;
- docs line counts or existence confirmed;
- backend tests pass if available;
- health/API endpoint returns real output;
- frontend route responds if a frontend container is running;
- Obsidian project note/map updated when this is Ryan's maintenance project.

## Final report

Report in Portuguese with:

- backup path/hash;
- current migration;
- number of sheets/files audited;
- docs and reports generated;
- real test/API/frontend outputs;
- explicit note that no screens/migrations/destructive DB changes were done;
- recommended next step: validate mappings before Phase 2.
