---
name: operational-spreadsheet-bases
description: Build operational system bases from existing Excel/CSV controls while preserving source columns, lineage, validation safety, API access, and visual spreadsheet-style analysis screens.
version: 1.0.0
author: Hermes Agent
metadata:
  hermes:
    tags: [spreadsheet-import, data-modeling, backend, frontend, operational-dashboard, maintenance]
---

# Operational Spreadsheet Bases

Use this skill when Ryan asks to turn an existing spreadsheet into a system base/module, especially for maintenance/officina controls such as horímetros, preventivas, abastecimento, backlog, falhas, materiais, or other operational planilhas.

The goal is usually not to normalize everything immediately. The first MVP goal is to preserve the spreadsheet faithfully, expose it safely in the system, and make it visual/filterable for analysis.

## Core principles

1. Preserve the original data before redesigning it.
2. Keep lineage for every imported row.
3. Avoid overwriting user edits in the app.
4. Prefer a simple mirror base for the first iteration.
5. Add visual filters and metrics so Ryan can analyze before deciding final rules.
6. Verify with real API/database/browser output before claiming the module works.

## Workflow

1. Inspect the source workbook/file.
   - Identify exact file path.
   - List sheets/abas.
   - Identify header row.
   - Count source rows and source columns.
   - Detect duplicate or blank headers.

2. Generate seed/staging data.
   - Create a CSV under `database/initial_data/` when the app uses seed data.
   - Add lineage fields before source columns:
     - `origem_planilha`
     - `origem_aba`
     - `linha_origem`
   - Preserve all source columns.
   - If headers repeat, keep the first as-is and suffix later ones as `Header (2)`, `Header (3)`, etc.

3. Model the database for faithful import.
   - For many-column operational spreadsheets, prefer:
     - typed lineage columns;
     - a `JSON`/`JSONB` column named `dados` for all source columns;
     - `created_at`;
     - unique constraint on `(origem_planilha, origem_aba, linha_origem)`.
   - This avoids creating 100+ rigid columns before Ryan finishes analysis.

4. Make imports idempotent.
   - If the table already has records, return `0` and do not import over current data.
   - This matters because Ryan may already have edited/validated records inside the app.

5. Expose API endpoints.
   - List endpoint returns:
     - `total`
     - `columns`
     - `items`
   - Detail endpoint returns one row with lineage and `dados`.
   - Add practical filters for likely lookup fields, plus broad `q` search across source values.

6. Build a visual table screen.
   - Add route and navigation item.
   - Show metrics:
     - total filtered;
     - displayed rows;
     - source column count;
     - total columns on screen.
   - Use a wide spreadsheet-style table.
   - Fixed lineage columns first; dynamic source columns from API after.
   - Limit initial visible rows and add “Mostrar mais” to avoid browser freezes.
   - If a planned module has a real generated CSV but its old database table was removed or deferred, create a read-only CSV-backed preview/API rather than silently recreating the table or inventing data. Make the UI explicit that it is source-planilha consultation only, preserve original headers/lineage, add only defensible calculated presentation fields, and defer writes/OS creation/scheduling until the data model is approved. See `references/read-only-csv-module-revival.md`.
   - When Ryan asks for a dedicated screen for equipment records from a reviewed/imported workbook, keep it separate from the official Base Consolidada screen and fetch the raw equipment list (`/api/v1/equipamentos?limit=5000`), not `base_consolidada=true`, so source-row counts remain faithful to the planilha. Add sheet-origin cards/counts, quick search across rendered values, “Somente com pendência”, row lineage (`origem_arquivos`/sheet/line), `Abrir` links to detail, and filtered export. See `references/equipment-spreadsheet-origin-screen.md`.
   - When adding an export button for a filtered spreadsheet/base screen, export the filtered dataset (`displayedItems` or equivalent), not only the currently visible/paginated slice (`visibleItems`). For a simple MVP without adding heavy dependencies, a client-side HTML table Blob with MIME `application/vnd.ms-excel`, UTF-8 BOM, `.xls` filename, escaped cell/header values, and export metadata (date/time, record count, active quick filter) is acceptable and opens in Excel/LibreOffice. If the download artifact cannot be inspected directly, add a focused disposable verifier that checks source wiring, live page button presence, live API fields, and removes itself after printing explicit PASS/FAIL lines; see `references/client-side-excel-export-verification.md`.
   - When Ryan asks to remove columns from a spreadsheet-style system screen, remove them from the single source of truth column configuration when possible so the table header, filter row and export all change together. Verify absence in both source and live DOM/served page, because a grep-only check can miss rendered filter labels or export-only columns.
   - When Ryan provides an exact column order, preserve that order for the requested leading fields and then arrange the remaining fields by operational usefulness (identifiers/status, cadastro, model/research, location/origin). Verify order from the rendered DOM headers, not only the source array. See `references/base-consolidada-table-column-refinement.md` for the session pattern.

7. Protect user changes before deploy.
   - If Ryan says he changed data in the system, create a database backup on the target environment before deploy/migration/import.
   - After deploy, verify both:
     - the new base was imported;
     - at least one known manual edit still exists.

8. When Ryan asks to merge spreadsheet data with banco/sistema, treat the system database/API as the primary deliverable, not a standalone spreadsheet.
   - Do not stop after generating a merged CSV/XLSX; that is only audit/conferência.
   - First identify the actionable update plan and separate it from calculated/export-only fields and Excel formatting artifacts.
   - Apply confirmed actionable changes to the maintenance system database/read model when that is the user's intent.
   - Recheck the update plan against the live API/database and report `pendências ainda não aplicadas = 0` before claiming the system is updated.
   - Keep the merged spreadsheet as evidence/audit, but explicitly state that the real outcome is in the system.

9. When Ryan asks to add equipment from a specific sheet/aba into an existing equipment system base, do an incremental import rather than a blind append.
   - Compare source rows against the current seed/live base by stable equipment key before writing.
   - Insert missing equipment, but for already-existing rows append/enrich lineage fields such as `origem_arquivos` and `origem_abas` instead of creating duplicates or silently skipping them.
   - Apply both persistent seed changes and live database/API changes when the wording is "adicionar ao sistema".
   - Do not rely on broad `q` search for lineage unless the endpoint explicitly searches origin fields; tests can fetch a bounded full list and filter by origin in code.
   - Verify with seed count, live API total, sheet-origin count, representative new/existing-lineage examples, Base Consolidada duplicate operational TAG count, backend tests, frontend build, and a browser search for one imported equipment.
   - See `references/incremental-equipment-sheet-import.md`.

10. Document in Obsidian.
   - Record source file/aba.
   - Record row/column counts.
   - Record schema/API/tela created.
   - Record backup path if a deploy touched a database with manual edits.
   - Record exact validation outputs.

## Replacing the system equipment base from Ryan-evaluated sheets

When Ryan provides an evaluated equipment workbook and asks to "levar esses dados para o sistema", treat it as a controlled replacement of the system equipment seed/live base, not only as report generation.

1. Backup first: create a DB dump under `/home/ryan/backups/manutencao-oficina/`, record SHA-256, and copy the previous seed CSV with a timestamped `.bak` suffix.
2. Transform the evaluated sheets into the current seed contract (for example `database/initial_data/ativos_candidatos_mvp.csv`) while preserving lineage (`origem_arquivos`, `origem_abas`, source sheet/line) and keeping `chave_ativo` unique.
3. Preserve Protheus/código as identifiers only; do not imply ERP integration in phase 1.
4. Replace the live equipment data only after backup; clear self-references such as `ativo_duplicado_de_id` before deleting/reimporting rows.
5. Update tests to the new official scope and counts; stale examples from an older larger base must be replaced with examples present in Ryan's new evaluated base.
6. Verify with backend tests, frontend build, API probes, browser/console check, and a focused disposable `/tmp/hermes-verify-...` script when the normal tests do not prove the exact data import contract. Remove any ad-hoc scripts before finalizing.
7. Document the import in Obsidian with source workbook/sheets, backup paths, counts, representative probes and command output.

See `references/evaluated-equipment-base-system-import.md` for the detailed workflow and pitfalls.

## Verification checklist

- Source row count confirmed.
- Source column count confirmed.
- Seed/staging file created and preserves duplicate headers safely.
- Migration/table exists.
- Import count in DB matches source count.
- API list returns expected `total` and `columns` count.
- Known filter returns expected row.
- Known source field is preserved in `dados`.
- Frontend route builds.
- Navigation shows the module.
- Browser page loads and filters work.
- Console has no new JS errors.
- Full project test/build command passes when available.

## Removing or consolidating spreadsheet-backed modules

When Ryan asks to remove a spreadsheet/base module entirely, treat it as both a UI and data-contract change, not just deleting a page. When he asks only to remove screens/menu entries, keep the scope frontend-only unless he explicitly asks to remove backend tables/API/data too.

1. Clarify the implied scope from the wording:
   - “remove a tela/card/menu” = remove frontend route/navigation and adjust links;
   - “remove o módulo/base/dados” = also remove backend router/import/table/migrations/tests.
2. Remove frontend routes and navigation entries for the module.
3. Update default `returnTo`/back-link behavior from detail pages so users return to the remaining canonical screen.
4. For full module deletion, remove backend router registration so stale API endpoints no longer expose the data.
5. For full module deletion, stop seed/import from loading that module.
6. For full module deletion, add a migration that drops obsolete table(s) when the request is to delete the base completely.
7. Remove or update tests for deleted endpoints; add/keep focused tests for the remaining active module.
8. Verify both positive and negative routes:
   - active pages return 200;
   - deleted pages return 404 when no dynamic fallback exists;
   - deleted API endpoints return 404 for full module deletion;
   - remaining API still returns expected totals/fields.
   - If a deleted route sits under a dynamic segment that remains (for example removing `/equipamentos/base-consolidada` while keeping `/equipamentos/[id]`), do not validate deletion by HTTP status alone. The dynamic route may render an invalid-ID screen with status 200. Verify the removed route folder/file is gone, build route list no longer includes the static route, and live HTML/menu no longer contains the removed labels/links.
   - If a true 404 is required for nonnumeric dynamic IDs, add a server-side invalid-ID guard compatible with the project. In Next.js 16/Turbopack dev, test `notFound()` carefully because it previously triggered `require is not defined` in an async App Router Server Component.
   - Verify the rendered navigation/HTML no longer contains removed labels or links, not just that the files were deleted.
9. If Next/Turbopack dev keeps stale deleted routes after file removal, clean the mounted `.next` cache/volume and recreate the frontend container before rechecking. See `references/next-app-router-screen-pruning.md`.
10. If the user gave a remote URL, explicitly verify the same checks against the remote after deploy. If SSH/credentials are unavailable, state that only local changes are applied and that the remote is still old; do not imply the remote changed.

## Deleting equipment records by TAG from the Base Consolidada

When Ryan asks to exclude specific equipment/TAG records from the database, treat it as a destructive data operation with persistent seed cleanup:

1. Resolve the requested TAGs through the same official display logic used by the Base Consolidada (`tag_operacional`, falling back to `tag_sugerida` or raw `tag`), not just raw DB columns.
2. Measure before deleting: current Base Consolidada total, requested/found/missing TAGs, and matched IDs/chaves/códigos/tipos.
3. Create and validate a DB backup before deletion. Use a descriptive path under `/home/ryan/backups/manutencao-oficina/` when working in this project.
4. If the records come from a seed/import CSV, copy the CSV first and remove the same records from the seed after deleting from the live DB. Otherwise a future empty import can reintroduce the deleted data.
5. Delete in one checked transaction: abort if requested TAGs are missing or if the match count differs from the requested count, unless Ryan explicitly accepts a partial operation.
6. Update tests/counts affected by the deletion and add an explicit absence assertion for the deleted TAGs.
7. Verify via live API, CSV inspection, automated tests, and a browser filter for at least one deleted TAG showing zero displayed rows.
8. Document backup paths, matched IDs/chaves, row-count changes, and verification output in Obsidian.

See `references/equipment-record-deletion-by-tag.md` for the detailed deletion-by-TAG workflow and pitfalls.

## Unifying duplicate operational columns

For equipment-style operational bases, when source fields repeat the same identifier (`chave_ativo`, `codigo_principal`, `codigo_operacional`, `bem`, `tag`, sometimes `placa` or `equipamento`), prefer UI/API presentation fields over exposing every duplicate as primary columns:

- `codigo_atual`: first usable value from `codigo_operacional`, `codigo_principal`, `bem`, then `chave_ativo`.
- `tag_operacional` or displayed TAG: validated TAG when available, otherwise suggested TAG, otherwise current TAG.
- keep raw source fields available for audit/detail, but make the main table readable with `TAG`, `Código atual`, `Equipamento`, `Modelo`, and analysis/validation fields.

- If `chave_ativo`, `codigo_principal`, `codigo_operacional`, `bem`, and/or `placa` repeat the same identifier, treat the repeated values as one official identifier. Prefer `codigo_principal` as the official displayed `codigo_atual`; hide/ignore repeated `codigo_operacional`, `bem`, and repeated `placa` in operational screens, while keeping raw fields available for audit/detail.

For model descriptions, separate confidence clearly:

- known commercial models can receive a concise catalog description;
- internal patterns like `AAA9999` should be labeled as internal/non-searchable and sent to validation;
- unknown models should say they need validation against internet/manual/plaqueta, not pretend a researched result exists.

When Ryan asks to "fazer todas as alterações sugeridas" after a data-quality review, turn recommendations into explicit API/UI fields instead of leaving them as a report only:

- add calculated `codigo_atual` and `codigo_atual_fonte`;
- add calculated `tag_operacional`;
- split model data into `modelo_informado`, `modelo_comercial`, `modelo_descricao`, `modelo_fonte`, and `modelo_confianca`;
- add an ordered `saneamento_prioridade` list for cleanup triage;
- add quick filters for high-volume cleanup classes such as model internal/vazio, tipo vazio, and marca vazia;
- verify a known API sample prints these calculated fields, not only that the page builds.

When Ryan asks to create filters from a Base Consolidada audit, convert the audit queue into durable backend/UI data instead of hard-coding only frontend heuristics:

- Add a computed API field such as `base_consolidada_filtros: list[str]` with stable machine keys for each cleanup queue.
- For duplicate TAG groups already unified in the official Base Consolidada, derive filters from the merge/audit note (`tag_consolidada=...`, `registros_unidos=...`) so the UI can expose “TAG duplicada na origem” while preserving one official row per TAG.
- Separate the broad duplicate-origin queue from “conflitos graves” by checking whether the merge note includes divergent important fields: `serie=`, `modelo=`, `placa=`, `cbm_grm=`, `codigo_principal=`, `codigo_operacional=`, `chave_ativo=`, or `bem=`.
- Add quick-filter cards in the exact cleanup order Ryan requested, with numbered labels and counts, e.g. TAG duplicada na origem → conflitos graves por TAG → equipamento sem nome → tipo operacional vazio → marca/modelo a corrigir → placa suspeita.
- Add a visible/exportable table column for the new filter keys (for example, `Filtros de saneamento`) so an Excel export preserves the cleanup queue each row belongs to.
- Report unique equipment counts for UI filters. If an audit CSV counted alert events and the UI counts consolidated equipment rows, call out the difference explicitly (for example, placa may show 14 alert events in the report but 7 unique official rows in the Base Consolidada).
- Verify with a focused backend regression test, full backend tests, frontend lint/build, API filter counts, and browser/UI evidence that clicking a quick filter changes the displayed count.

### Follow-up cleanup rules for equipment consolidated bases

If Ryan later corrects the cleanup/filter logic in the Base Consolidada, apply the correction as data-contract/UI behavior, not just copy changes:

- If Ryan says `TAG atual parece código` is expected, remove that quick filter and stop treating it as a cadastral issue. Keep `tag_comparacao` available for audit if useful, but do not surface it as a pending cleanup class.
- If Ryan says duplicated fields should be unified, present official consolidated fields (`codigo_atual`, `tag_operacional`, `placa_classificada`, `identificadores_oficiais`) and an audit/export column such as `campos_mesclados_identificador`. A filter/card named `Campos duplicados mesclados` is acceptable when Ryan explicitly asks to see the merge queue; describe it as audit/mesclagem, not as an error by itself.
- When Ryan asks for a broad inconsistency view, add a computed filter key such as `inconsistencia_cadastral_geral` that groups real pending queues/conflicts (missing equipment/type/brand/model, suspicious plate, duplicate TAG origin, severe TAG conflicts, cadastral pendencies). Keep duplicated repeated identifiers separate unless they also have another real inconsistency.
- If Ryan says model/equipment research may be general internet instead of official catalog, change wording/source away from `catalogo oficial` and expose an exportable per-row search query such as `pesquisa_geral_internet` built from marca/modelo/tipo/código/TAG; do not claim live web research was completed for all rows unless it was actually fetched.
- For `Código atual X Placa`, classify a value as `placa_classificada` only when it matches a real plate pattern and the asset context accepts plates (truck, vehicle, van, utility, etc.). If a code coincidentally matches a plate regex but the context is an internal/non-plate equipment code, keep it as `codigo_atual`/chave and do not move it to placa. In Ryan's maintenance base, these machine families do **not** use plate and should be desconsideradas in plate validation: escavadeiras hidráulicas, trator de esteira, motoniveladora, caminhão articulado, pá carregadeira, and gerador.
- For `Tipo vazio`, infer `tipo_operacional` from original `tipo`, then from `descricao`, researched/model description, equipment name, model, and brand. Include `tipo_fonte` so the table distinguishes original values from inferred ones.
- Verification should assert both source and rendered page absence of removed filters/labels, plus representative API samples: one vehicle/truck with a valid plate classified, and one internal code that remains code/chave.

## Auditing inconsistencies and duplicates in Base Consolidada

When Ryan asks to "analisar a Base Consolidada", "ver inconsistências" or "informações duplicadas", run a read-only audit first; do not jump straight to data cleanup/deletion.

Recommended audit workflow:

1. Query both read models:
   - raw source endpoint/table, e.g. `/api/v1/equipamentos?limit=5000`;
   - official consolidated endpoint, e.g. `/api/v1/equipamentos?base_consolidada=true&limit=5000`.
2. Report both totals separately. The official Base Consolidada can correctly show zero duplicated `tag_operacional` while the raw base still contains duplicate source rows for audit.
3. Measure duplicate groups at both levels:
   - raw duplicated `tag_operacional` groups and rows involved;
   - official duplicated `tag_operacional` count after consolidation;
   - official duplicated `codigo_atual` count;
   - raw duplicate identifier counts for `tag`, `cbm_grm`, `placa`, `serie`, `asset_id`, `codigo_cliente`, etc.
4. Treat repeated identifiers inside one row (`chave_ativo`, `codigo_principal`, `codigo_operacional`, `bem`, `frota`, sometimes `placa`) as redundancy/unification evidence, not automatically an equipment duplicate. Summarize separately as "campos repetidos na mesma linha".
5. For inconsistencies, combine calculated API fields (`pendencias_cadastrais`, `saneamento_prioridade`, `modelo_confianca`, `placa_status`, `tipo_fonte`) with extra empty-field checks.
6. Do not flag blank `tag_operacional` as an inconsistency by itself. In Ryan's rules, light vehicles/vans/caminhonetes may legitimately have no operational TAG. Only flag TAG blank when the API/rule says the asset is TAG-applicable, such as `tag_sugerida_nao_calculada`.
7. Generate an Obsidian report plus CSV work queues under the project, preferably a dated folder/note such as `10 - Analises Base Consolidada/`:
   - summary markdown report;
   - inconsistencies queue;
   - raw duplicated operational TAG groups;
   - conflicts inside duplicated TAG groups;
   - duplicate identifiers by field;
   - repeated identifiers within the same raw row.
8. Final answer should distinguish: "Base Consolidada oficial" vs "base bruta/origem" and recommend a cleanup order rather than implying every duplicated source value is a real duplicate equipment.

## Unifying repeated TAGs in a consolidated equipment base

When Ryan reports duplicated TAGs in the Base Consolidada, treat it as consolidation/read-model behavior, not just a visual hide:

1. Measure the problem first via the API/read model:
   - total rows;
   - filled operational TAG count;
   - number of duplicated TAGs;
   - number of rows inside duplicated TAG groups;
   - representative examples.
2. For the official Base Consolidada endpoint/screen, group by the official operational TAG (`tag_operacional`, falling back to suggested/current tag when needed).
3. Produce one official row per TAG while preserving original DB/source rows for audit unless Ryan explicitly asks to physically rewrite/delete records.
4. Choose the canonical row with deterministic priority:
   - validated record first;
   - higher confidence score;
   - more populated fields;
   - lowest ID or stable key as final tie-breaker.
5. Merge non-destructive audit fields such as `origem_arquivos`, confidence/motive text, and validation observations.
6. Record the union in an audit/detail field such as `observacao_validacao`, including `tag_consolidada`, `registros_unidos`, joined IDs/chaves, and differing important fields.
7. Add a regression test asserting no duplicate operational TAGs remain in the Base Consolidada response and spot-checking known merged tags.
8. Verify the live API and UI after restarting/reloading the backend: the official total should drop by the duplicate surplus and duplicated TAG count should be zero.

### Ryan-validated TAG normalization rules

When Ryan provides concrete TAG equivalences, encode them as tag-generation rules and API regression tests, not one-off manual edits:

- `CAMINHAO PIPA` / `CAMINHAO PIPA IRRIGADOR` use sigla `CP`, not `CPI`. Examples validated by Ryan/project data: `4513087 -> CP-087`, `4513091 -> CP-091`, `4123524 -> CP-524`, `CBM551/Z148551 -> CP-551`, `CBM553/Z148553 -> CP-553`.
- Internal compact machine codes in the form `M` + operational sigla + internal number should normalize to the official operational TAG using the last two digits once the equipment type supplies the operational sigla. Examples: `MEH35002 -> EH-02`, `MTE18002 -> TE-02`.
- `MOTOBOMBA` uses sigla `MB` plus the last two digits of the operational code. Examples: `Z1482001 -> MB-01`, `Z1482005 -> MB-05`, `Z1482031 -> MB-31`. Do not generate fallback `MOT-001` tags.
- In Ryan's base, any equipment code starting with `Z` indicates rented equipment. For rented `MOTOBOMBA` records, short plate/serial values like `ITU111`, `ITU575`, `ITU709`, `ITU710`, and `ITU734` are valid operational identifiers, not suspicious license-plate errors; classify them separately (for example `placa_motobomba_alugada_validada`) and allow Ryan to validate those equipment rows.
- Explicit special mappings validated by Ryan override fallback initials: `CARRETA BAU OFICINA MOVEL / 4191001 -> BF-001` (not `CBO-001`) and `CAMINHAO TANQUE ABAS / Z148404 -> CT-404` (not `CTA-404`).
- Ryan corrected TAG display/generation after reviewing `Base Atual.xlsx`: `CAMINHAO COMBOIO` records from `Base UTM` with TAG/chave like `CBM-402`, `CBM-403`, `CBM-404` must stay/display as `CBM-402`, `CBM-403`, `CBM-404`; do not convert comboio CBM records to `CA-402/403/404`. `CAMINHAO CARROCERIA` may still normalize to `CA-xxx` unless Ryan provides a contrary source example.
- Apply these patterns across equivalent equipment, then let the Base Consolidada duplicate-TAG unifier merge rows under the corrected official TAG.
- Verification should include: unit tests for the tag builder, Base Consolidada API tests for merged examples, live API duplicate-tag count, and a browser-filter check for at least one corrected TAG.

## Auditing an official equipment TAG/code source of truth

When Ryan provides an official TAG/code workbook and calls it the source of truth, do a read-only audit and sync preview before any database write.

1. Inspect every sheet and detect the cadastral sheet by headers, row counts and value patterns.
2. Infer column meaning by both names and data compatibility. Example from Ryan's maintenance project: `TAG GRM` maps to operational TAG fields, `TAG CBM` may behave like current/operational code despite the CBM name, and `TAG PROTHEUS` should be treated as an official code identifier, not an ERP integration key in phase 1.
3. Compare against both the physical/current equipment base and the official Base Consolidada/read model.
4. Match with multiple identifiers and confidence scoring; never rely on a single field if collisions are possible.
5. If the official workbook lacks full cadastro fields (type, brand, model, plate, serial, company, location), do not use those missing columns to erase existing richer system data.
6. Generate mandatory docs/reports first (`auditoria_tags.md`, `mapeamento_campos.md`, `divergencias_encontradas.md`, `plano_sincronizacao.md`, `comparacao_tags.json`, `divergencias.csv`, `campos_equivalentes.csv`) and wait for confirmation before writing.
7. Mark conflicting identifiers and low-confidence matches for manual review even when one individual field has high similarity.

See `references/equipment-tags-source-of-truth-audit.md` for the detailed pattern, required reports, action labels and verification checklist.

## RAW → STAGING → CURATED migrations for operational bases

When Ryan asks for a senior data/database/backend normalization of an existing spreadsheet-backed system, do not stop at visual filters or a report. Use an expand-only, reversible architecture migration:

1. Inspect project and DB first; create `docs/diagnostico_banco_atual.md` before changing schema.
2. Create and validate a full DB backup; record path, size and SHA-256.
3. Add RAW/STAGING/CURATED structures by migration without removing the current legacy table/read model.
4. Keep current APIs/telas/exportação working as a compatibility layer.
5. Migrate current official rows into `ativo` by preserving `codigo_atual`; move identifiers to `ativo_identificador`; write field-level provenance to `valor_origem`; write unresolved conflicts to `inconsistencia_dado`.
   - If reprocessing curated data after a spreadsheet correction, rebuild/truncate dependent curated domain tables together (`ativo`, `ativo_identificador`, `valor_origem`, `inconsistencia_dado`, `modelo_ativo`, `fabricante`, `tipo_ativo`, `empresa`, `situacao_ativo`, `localizacao`) or make inserts idempotent with `ON CONFLICT`. Otherwise reruns can fail on unique domain keys such as `uq_tipo_ativo_nome_normalizado` even though the legacy source table was updated correctly.
6. Add quality APIs and a dashboard screen for imports, completeness and inconsistencies.
7. Generate docs and `reports/migration_report.json`.
8. Verify with backend tests, frontend lint/build, API probes, browser load and an ad-hoc script.

See `references/raw-staging-curated-migration.md` for the detailed checklist, table pattern, backup gate, normalizers, UI/API expectations and acceptance checks.

## Backlog operacional

O módulo Backlog foi implantado com importação controlada da aba `BD` (migrações 0021-0023; modelo BACKLOG pai + itens peça/serviço; agrupamento por TAG+PROBLEMA+OS; Base de Peças; preview/revisão/confirmação idempotente). Veja a skill `backlog-operacional-modulo` para o estado, pendências (ex.: concorrência do número BLG) e como promover a planilha real. Comandos de teste: `docker compose exec -T backend pytest -q` (evitar `run --rm`/test-all.sh).

## References

- `references/pcm-cmms-phase1-audit.md` — read-only Phase 1 audit pattern for evolving Ryan's maintenance system into PCM/CMMS: backup gate, project/DB/spreadsheet inspection, required docs/reports, count(*) pitfall, and verification before any Phase 2 implementation.
- `references/maintenance-system-state-review.md` — broad current-state review pattern for Ryan's maintenance system: verify repo/runtime/API/DB/CSV/test evidence, separate working modules from placeholders, and prioritize source-of-truth alignment before adding more modules.
- `references/raw-staging-curated-migration.md` — expand-only migration pattern for evolving Ryan's spreadsheet-backed maintenance bases into RAW/STAGING/CURATED with backup gate, provenance, inconsistency registry, quality dashboard and rollback docs.
- `references/spreadsheet-mirror-import.md` — condensed pattern from the Horímetros implementation session, including JSON mirror schema and deploy-safety checklist.
- `references/equipment-official-fields-and-saneamento.md` — equipment-base pattern for calculated official fields, model confidence metadata, sanitation priority queues, and targeted verification.
- `references/base-consolidada-export-and-tag-union.md` — pattern for Excel export buttons and API-side unification of repeated operational TAGs in the Base Consolidada.
- `references/equipment-spreadsheet-origin-screen.md` — pattern for adding a separate equipment screen for reviewed/imported workbook rows, preserving sheet/line counts, raw API totals, quick search, pending filter, detail links, filtered export, and focused ad-hoc verification.
- `references/incremental-equipment-sheet-import.md` — pattern for adding a single sheet into an existing equipment base: insert missing rows, enrich lineage for existing rows, update live DB and seed, and verify origin counts/API examples.
- `references/equipment-tag-normalization-rules.md` — Ryan-validated TAG normalization examples for CP water trucks and compact internal MEH/MTE-style machine codes.
- `references/equipment-record-deletion-by-tag.md` — checklist for destructive deletion of equipment records by operational TAG, including DB/CSV backups, seed cleanup, tests, API checks, and Obsidian documentation.
- `references/equipment-tags-source-of-truth-audit.md` — read-only audit pattern for official TAG/code workbooks such as `TAGS.xlsx`, including intelligent field mapping, confidence scoring, divergence classes, sync-preview reports and safety rules before database writes.
- `references/base-consolidada-table-column-refinement.md` — UI pattern for removing/reordering Base Consolidada table columns from the shared column contract, keeping filters/export aligned and verifying live DOM order.
- `references/next-app-router-screen-pruning.md` — Next.js App Router route/menu pruning pattern for spreadsheet-backed screens, including dynamic-route fallback checks and Turbopack `.next` cache cleanup after structural route deletion.
- `references/client-side-excel-export-verification.md` — focused pattern for client-side Excel export buttons on operational screens, including filtered dataset export, HTML Blob `.xls`, live page/API probes, and disposable verifier cleanup.
- `references/read-only-csv-module-revival.md` — pattern for reviving/developing a planned module from a real generated CSV when the former DB table was removed or deferred: read-only API/UI, original headers/lineage, defensible calculated status, focused tests, browser/live verification, and explicit non-actions.
