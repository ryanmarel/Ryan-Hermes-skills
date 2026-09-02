---
name: maintenance-system-lean-development
description: Use for lean Manutenção Oficina system development.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [maintenance, pcm, token-economy, spreadsheet-import, equipment-ui]
---

# Maintenance System Lean Development

## When to use

Use when Ryan asks to implement/refine the Manutenção Oficina system and wants focus on development, minimal chatter, and no unnecessary Git/Obsidian/process overhead.

## Operating mode

1. Focus on code, database, import, API, and UI changes.
2. Do not run Git workflows unless Ryan asks for commit/branch/diff.
3. Do not update Obsidian/project docs unless Ryan asks.
4. Avoid long reports, repeated context recap, and broad audits.
5. Use compact tool output; summarize counts and validation only.
6. Still verify real behavior before saying done.

## Safe patching (critical)

**DANGER: `replace_all=true` with short/common patterns** — never use `replace_all=true` with patterns shorter than ~6 chars (like `))`, `=>`, `}`, `];`, `)}`). These appear dozens of times in real code and the patch will destroy the file by replacing unintended matches. Always use a terminal command (`sed`, `grep -n` first for uniqueness) or craft a long, unique `old_string` with surrounding context (5+ lines).

**DANGER: `git checkout` as "undo last patch"** — `git checkout <file>` restores the committed/index version and silently destroys ALL uncommitted changes, not just your last edit. Before any risky edit, make a backup:
```bash
cp file.tsx file.tsx.bak.$(date +%s)
```
To undo only your last patch, use the backup, or if no backup exists, restart from session history context.

## Minimum validation

- Backend/API/data change: targeted tests for affected endpoints/services.
- Spreadsheet import: source hash, import counters, DB count, and one real sample record.
- Frontend/UI change: `npm run lint` and `npm run build`.
- Critical UI flow: quick browser/Playwright smoke test only for changed screens.
- Database mutation: backup only when destructive/broad or before risky data changes.

## Equipment deletion with relational dependencies

When `DELETE /api/v1/equipamentos/{id}` returns 500, do not hide the database error or retry blindly. Inspect the backend traceback and enumerate every foreign key referencing `equipamentos.id` from `information_schema` before changing the endpoint.

Use this sequence:

1. Reproduce with the exact equipment ID and capture the complete PostgreSQL constraint error.
2. Query all referencing tables and their `delete_rule` (`RESTRICT`, `SET NULL`, or `CASCADE`).
3. Count dependent rows for the affected equipment before mutating data.
4. Preserve historical/operational records: never delete internal service orders merely to unblock equipment deletion.
5. For `RESTRICT` relation tables that represent memberships or links (for example `equipamento_obra`), explicitly delete the link rows first, flush, then delete the equipment in the same transaction.
6. For `RESTRICT` operational records (for example internal work orders), return HTTP 409 with a user-readable explanation instead of allowing an IntegrityError to become HTTP 500.
7. Verify the fix against the exact ID without deleting production-like data during diagnosis; a transaction with `ROLLBACK` can confirm the SQL sequence safely.

Keep the frontend error handler reading `detail`, so deliberate 409 responses are shown to the user. See `references/equipment-delete-fk.md` for the PostgreSQL inspection and verification recipe.

## Windows Obsidian vault verification

When Ryan reports that Obsidian on Windows changed, disappeared, or opened the wrong content, do not assume the Linux path from project context is the active Windows vault.

1. Read the Windows Obsidian registry at `C:\\Users\\<user>\\AppData\\Roaming\\obsidian\\obsidian.json` to identify the vault path actually marked `open`.
2. Inspect that path directly through `/mnt/c/Users/...`; record file count, root folders, recent modification times, `.obsidian/workspace.json`, and project-note presence before changing anything.
3. Distinguish the active vault from the documentation mirror. The project sync script writes to `Sis. Manutenção/Documentação Manutenção`; it does not update the active vault unless explicitly configured to do so.
4. Check the sync manifest for `obsidian_encontrado`, `total_arquivos`, `copiados`, and `inalterados`. `obsidian_encontrado=None` means the sync did not touch the vault.
5. Report path mismatch or reorganization as the likely cause when the active vault is healthy but expected legacy folders/files are absent. Do not restore, move, or overwrite notes without explicit user approval.

## Removing obsolete frontend screens and routes

When Ryan asks to remove a screen identified by its URL, remove the route itself rather than only hiding its sidebar link.

1. Inspect the route page, sidebar arrays, dashboard cards, redirects, breadcrumbs/title logic, and tests for exact references.
2. Remove the page file so the build no longer lists the route; do not leave an empty placeholder unless Ryan asks for a redirect.
3. Redirect legacy aliases that still need a destination (for example `/os`) to the maintained operational screen, not to the removed route.
4. Remove the obsolete sidebar entry and update active-route/title/breadcrumb logic only when it explicitly references the deleted screen.
5. Update tests to assert the replacement screen and the reduced submenu count; do not keep assertions for the removed label.
6. Validate both `npm run build` (route manifest must omit the path) and an HTTP request to the removed URL (expected `404`).
7. If browser tests unexpectedly show the old screen after a source change, recreate the frontend container/cache before changing application code; distinguish stale runtime/cache from a real test failure.

## CBM design-system audit and application

When Ryan asks to analyze/apply the CBM design system, perform a token-first refactor instead of scattering per-page colors.

1. Load the official CBM palette: navy `#152663`, royal `#1D4F91`, green `#089967`, turquoise `#449EA3`, orange `#F56733`, red `#C00000`, and borders `#D9D9D9`/`#E7E6E6`.
2. Audit existing tokens, font stacks, direct hex values, table headers, buttons, focus states, sidebar and status colors before editing.
3. Preserve current operational structure and routes; first centralize tokens and update shared CSS (`tokens.css`, `components.css`, `layout.css`, `tables.css`, `dashboard.css`).
4. Use Segoe UI as the primary family, Azul Marinho for authoritative table headers/sidebar, Azul Royal for primary actions/links, and semantic status colors for success, warning and critical states.
5. Remove invalid or legacy token references discovered during the audit; do not leave mixed aliases that silently fall back to browser defaults.
6. Write `docs/diagnostico_interface_atual.md` and `docs/design_system.md` for a project-wide design request, then run `python3 scripts/sync-documentacao-windows.py` when repository rules require it.
7. Verify with targeted ESLint, `npm run build`, and a focused Playwright smoke test for a representative table/filter route. Report that the first pass is a shared-foundation refactor if page-specific visual QA remains.

Keep this class of work visual-only unless the user explicitly requests data/API behavior changes.

## Shared action menus for operational list screens

When several list screens expose the same source/import/export controls, group them behind one compact `Ações` trigger instead of repeating buttons in each toolbar. Keep the action list in the shared component that owns the screen variants, so the behavior is consistent across Relação EMS, CBM and Alugados while variant-specific exports remain explicit.

Implementation rules:

1. Reuse the existing `frontend/app/components/action-menu.tsx` before creating another dropdown.
2. Build one `getActionMenuItems()` (or equivalent) with the screen-specific actions and render one `<ActionMenu actions={...} triggerLabel="Ações" />`.
3. Keep hidden file inputs in the page, but invoke them only from the menu item's click handler.
4. React Compiler / `react-hooks/refs` can reject a render-time call chain when the action factory closes over `ref.current`. Avoid passing a helper that reads the ref into the factory; use a click-time callback that resolves the input by a stable DOM id, or otherwise isolate the ref read strictly inside the event handler.
5. Update UI tests to open `Ações` before asserting `role="menuitem"` entries; do not keep assertions for the removed toolbar buttons.

This pattern is documented for future reuse in `references/shared-action-menu.md`.

## Manual equipment creation from CBM and Alugados lists

When the user requests an add-equipment action specifically on `/equipamentos/cbm` and `/equipamentos/alugados`, implement it in the shared relation/list component rather than duplicating page-specific forms.

1. Put `Cadastro Equipamento` inside the existing `Ações` menu for both variants; do not add another visible toolbar button.
2. Reuse the master `POST /api/v1/equipamentos` endpoint and extend its create schema additively with all fields required by the Dados Equipamento section: código, código cliente, equipamento, tipo, marca, modelo, placa, série, ano, capacidade, situação, empresa, localização and observation.
3. Send the source context explicitly:
   - CBM: `origem_aba = 'EQUIPTOS CBM'`, `modalidade_posse = 'PROPRIO'`;
   - Alugados: `origem_aba = 'BASE ALUGADOS'`, `modalidade_posse = 'ALUGADO'`.
4. Represent the classification with two mutually exclusive checkboxes labeled `Equipamento EMS` and `Equipamento Apoio`. Persist the selected category in the master record; when EMS is selected, create the `EquipmentWorksite` link for the configured EMS worksite in the same transaction. When Apoio or neither is selected, do not create an EMS link. Neither selected means the equipment remains only in the source base where it was registered.
5. Use a fixed overlay (`position: fixed; inset: 0`) with high z-index for the cadastro form, not a plain non-modal `dialog open`; stop propagation inside the card and close when the overlay itself is clicked. Keep the modal scrollable and wide enough for a two-column `form-grid`.
6. Preserve duplicate-code validation and return the created record so the list can refresh and show a success message.

Do not create a second equipment table for CBM or Alugados. These are views of the same master record; only source/ownership metadata and the optional EMS relation differ.

## Detail-relation screens backed by master equipment

When a workbook contains a detail relation sheet such as `RELAÇÃO APOIO` in addition to master sheets `EQUIPTOS CBM` and `BASE ALUGADOS`, implement the screen as a filtered view of the existing master read model.

1. Verify the importer already declares the sheet as a detail sheet and confirm the real workbook counts with `analyze_current_base()` before adding new backend structures.
2. Preserve one master `Equipment` record: merge detail rows into the master using stable identifiers (`chave_ativo`, `codigo_principal`, `codigo_cliente`) and keep grouped JSON fields for detail data.
3. Reuse the shared relation/list component with `title`, `sourceSheet`, and `basePath` props. The general endpoint should receive `origem_aba=<detail sheet>`; use the EMS-specific endpoint only where worksite-link semantics require it.
4. Add the route to `app/components/app-shell.tsx` (the real sidebar source), including `equipmentSections`, `titleFor`, `breadcrumbFor`, and clean-list handling. Add a navigation test for the new subarea.
5. Pass the same origin/possession filter into `ExportDialog`; otherwise a filtered relation can export the entire equipment master.
6. Do not create a separate Apoio/CBM/Alugados table. The relation screen must show fields from the master plus detail-sheet enrichment.

See `references/detail-relation-view.md` for the importer, route, export, and verification recipe.

## Relação Apoio: insertion and workbook exports

When a detail-relation screen such as `/equipamentos/apoio` must behave like EMS, but its source is the CBM/Alugados master base:

1. Add `Inserir Equipamento` to the shared `Ações` menu. Search by `codigo_principal`, `codigo_cliente`, or `cbm_grm`; do not create a second `Equipment` row.
2. Use a dedicated relation endpoint (for example `POST /api/v1/equipamentos/apoio/vinculos`) that validates the equipment belongs to `EQUIPTOS CBM` or `BASE ALUGADOS`, rejects an existing Apoio membership with 409, and marks the master record with `origem_aba = 'RELAÇÃO APOIO'` while preserving the original master origin in `origem_arquivos`.
3. Keep `Inserir Equipamento` distinct from the manual cadastro form: insertion links an existing master record; cadastro creates a new master record.
4. Add `Exportar Apoio` as a dedicated GET export route. Read the real workbook header before coding; the current Apoio sheet has 31 columns and its row/header lengths must match exactly. Reuse the master plus grouped mobilização/desmobilização/document data, and keep the sheet title `RELAÇÃO APOIO`.
5. Keep a separate generic `Exportar` action that opens the same column-selection dialog used by EMS, passing `origem_aba='RELAÇÃO APOIO'` so it never exports the full equipment master accidentally.
6. Verify with a real DB/read-model count and assert `len(headers) == len(row)` for one exported record before claiming the export is compatible.

See `references/support-relation-actions.md` for the endpoint, action-menu, export-shape, and verification pattern.

## Alembic migration chain repair (critical)

When removing old migration files, you must fix the chain. Simply deleting a migration file breaks every migration whose `down_revision` references it.

1. Find all dependents: `grep -r 'down_revision = '''<old_revision_id>''' migrations/versions/*.py`
2. For each dependent, update BOTH the docstring `Revises:` AND the code `down_revision =` to point to the surviving previous revision.
3. The chain must be continuous: 0001 → 0002 → 0003 → ... → 00NN (no gaps).
4. Example: removing `0004_horimetros` means `0005`'s `down_revision` changes from `0004_horimetros` to `0003_preventivas`.

## Authentication rate limiting with progressive lockouts

When changing local authentication lockout behavior, keep the policy explicit and testable:

- 3 failed attempts: 1 minute;
- next 3 failures: 5 minutes;
- next 3 failures: 15 minutes;
- 12 or more failures: 30 minutes.

Implement the limiter with a schedule such as `(60, 300, 900, 1800)` seconds and a failure window long enough to preserve the progression (the local implementation uses 3600 seconds). A successful login must clear both attempts and the active lockout. The HTTP 429 detail should report the current tier rather than a hard-coded duration.

Verification pattern:

1. Add a focused test for each threshold and for reset-after-success.
2. Run the focused test and observe the expected RED result before implementation.
3. Restart only the backend to load Python changes; the limiter is in-memory, so this also clears transient local lockouts without changing the database.
4. Run the complete backend suite in the isolated pytest database and verify the backend healthcheck.
5. Confirm `auth_usuario.password_changed_at` and audit rows were not changed by the tests; never print password hashes or tokens.

The local authentication recovery skill contains the endpoint-specific reset and cookie guidance.

## Docker workflow for backend changes

The backend runs in Docker with volume mounts — code changes are live, pip installs are NOT.

### Invariantes locais obrigatórios

- Desenvolvimento: `docker-compose.dev.yml` executa o backend como `${LOCAL_UID:-1000}:${LOCAL_GID:-1000}` para ler arquivos bind-mounted do usuário. Produção continua usando o `appuser` não-root da imagem.
- Testes: pytest nunca pode usar `manutencao_oficina`. O `conftest.py` cria uma cópia PostgreSQL `manutencao_oficina_pytest_<pid>`, encerra conexões ociosas apenas para clonar, direciona os testes à cópia e a remove ao sair. Verifique o banco principal antes/depois da suíte.
- Dependências frontend: após alterar `package-lock.json` ou Next.js, reconstrua a imagem e recrie os volumes de cache `frontend_node_modules` e `frontend_next`; caso contrário, o container pode continuar executando a versão antiga. Confirme com `docker exec <frontend> node -p 'require("next/package.json").version'`.
- Metadados Docker corrompidos: primeiro valide `pg_dump`, arquive `/var/lib/docker/containers`, preserve `/var/lib/docker/volumes`, recrie apenas os metadados e só então reconstrua a stack. Nunca use `down -v` nessa recuperação.
- Depois de qualquer recuperação, exija nomes normais de containers, três healthchecks verdes, `docker compose ps` funcional e ausência de `RWLayer`/`parent snapshot` no journal.

| Need | Action |
|---|---|
| Modify .py files | `docker compose up -d backend` (restart, no rebuild) |
| Install new pip dependency | Add to `requirements.txt`, then `docker compose build backend` |
| Drop old table for re-migration | `docker exec manutencao-oficina-db psql -U manutencao -d manutencao_oficina -c \"DROP TABLE IF EXISTS x CASCADE;\"` |

**Pitfall: `docker compose restart` vs `stop + up -d`.** If the container fails to start (bad start.sh flag, crash-loop), `docker compose restart` fails immediately. Use `docker compose stop backend && docker compose up -d backend` instead so Docker recreates the container and logs the real error.

**Pitfall: stale pycache.** After modifying .py files, old `.pyc` caches can mask your changes. Even after `docker compose restart`, Python may serve the cached bytecode. Clear with:
```bash
docker exec manutencao-oficina-backend find /app/backend -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null
docker compose -f docker-compose.yml restart backend
```

**Pitfall: snapshot fields don't auto-flow to API response.** When you add a field to `_equipment_snapshot()` (or any data source dict), it does NOT automatically appear in the API response. You must explicitly include it in the result dict construction in `dashboard_horimetros()`, `grafico_horimetros()`, or wherever the response is built. Debug by checking `list(data[0].keys())` on the API response.

**Pitfall: Uvicorn unknown flags.** `--max-file-size` is not a valid uvicorn flag (it's `--h11-max-incomplete-event-size`). Always check `uvicorn --help` before adding custom flags.

**Pitfall: `@router.get` for download endpoints, not `@router.post`.** Browser download links and `<a href>`, `window.location`, and `<a download>` all issue GET requests. If a download endpoint is registered as `@router.post`, the response will be **405 Method Not Allowed**. Always use `@router.get` for file-download endpoints. For endpoints that accept complex parameters (like a list of columns), use query strings with `Query()`:

```python
@router.get('/export/custom')
def export_custom(
    colunas: Annotated[str, Query(description='Colunas separadas por vírgula')],
    origem_aba: Annotated[str | None, Query(alias='origem_aba')] = None,
):
```

**Pitfall: `openpyxl` — `wb.active` is None after removing the default sheet.** On a fresh `openpyxl.Workbook()`, calling `wb.remove(wb.active)` removes the only sheet, making `wb.active` return `None`. Any subsequent `ws.title = ...` raises `AttributeError: 'NoneType' object has no attribute 'title'`. Keep the default sheet. If you need a clean slate, overwrite the default sheet name instead of removing it.

**Pitfall: `openpyxl` generates .xlsx, not .xlsm.** The `openpyxl` library always produces standard `.xlsx` files (no VBA macros). Using extension `.xlsm` causes Excel to reject the file with "formato ou extensão inválida". Always use `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet` as media type and `.xlsx` as extension.

**Pitfall: Full page-size (limit=0 / "all rows").** When the user wants a "Full" option that shows all rows without pagination:
- Backend: set `limit: Annotated[int, Query(ge=0, le=100000)] = 0` and translate `0` to `100000` internally.
- Frontend: add `pageSizeOptions = [0, 50, 100, 200]` with `0` meaning "Full". `normalizePageSize` defaults to `0`. When `pageSize === 0`, hide pagination controls and the "Mostrando X-Y de Z" counter. Send `limit=100000` to the API. Guard against division by zero in `normalizeOffset()` and `canNext`/`canPrevious`/`totalPages` calculations.

**Pitfall: React hooks must be before any early return.** In a component that renders differently based on a condition (e.g. auth pages vs internal pages), ALL hooks (`useState`, `useEffect`, `useContext`, `useRef`) must be declared before the `if (...){ return }` block. Moving the early return after hooks fixes the "React has detected a change in the order of Hooks" error.

For pip deps, the container is a Python slim image — no `curl`/`requests`/`sqlite3` available. Use `urllib` from Python for HTTP tests inside the container.

## Navigation sidebar: the real sidebar is in AppShell, not navigation.tsx

The visible sidebar navigation is in `app/components/app-shell.tsx`, NOT in `app/navigation.tsx`. The `navigation.tsx` file is a separate component that is NOT imported by the layout — editing it does nothing.

When adding a new section to the sidebar:

1. Add the link to `equipmentSections` array (sub-items under "Gestão de Equipamentos") or create a new `sections`-style array for a new collapsible section.
2. Add a `[section]MenuOpen` state variable and `is[Section]MenuVisible` computed boolean.
3. Add the collapsible `<div className="sidebar-equipment-menu">` block in the JSX, after the existing equipment menu.
4. Update `titleFor()` and `breadcrumbFor()` to handle the new route paths.
5. Update `isCleanEquipmentListPage` if the new page is a clean list (no hero/topbar).
6. Remove the link from the old section if it was moved from one menu to another.

## Importing from real Excel files

**Always validate column indices against the actual file before hardcoding them.**

```python
from openpyxl import load_workbook
wb = load_workbook('/path/to/file.xlsx', data_only=True)
ws = wb.active
for i, row in enumerate(ws.iter_rows(min_row=1, max_row=5, values_only=True), 1):
    print(f'Row {i}: Col 3={row[3]}, Col 11={row[11]}')
```

Common Excel quirks to handle:
- **Headers may span 3+ rows** — skip them with `min_row=4` not `min_row=2`
- **Dates** come as `datetime` objects — convert with `.strftime('%Y-%m-%d')`
- **Empty/invalid dates** show as `  /  /` or `//` — filter these out
- **Times** come as `datetime.time` objects — convert with `.strftime('%H:%M')`
- **Numeric codes** (frota, IDs) come as `int` or `float` — convert with `str(int(value))`
- **Empty cells** may be `None` or the string `'None'`
- **Duplicate rows** — deduplicate by (frota, date, horimeter) before inserting

## PROTHEUS code rule

The `protheus` field is a computed derivation from `codigo_principal`:
- If `codigo_principal` starts with `CBM-`, replace `CBM-` with `Z148` (e.g. `CBM-001` → `Z148001`)
- Otherwise, `protheus` = `codigo_principal` (pass-through)

Implement as a `@computed_field` on the Pydantic schema, not a stored DB column:

```python
@computed_field
@property
def protheus(self) -> str | None:
    codigo = _clean_text(self.codigo_principal)
    if not codigo:
        return None
    codigo = codigo.upper()
    if codigo.startswith('CBM-'):
        return 'Z148' + codigo[4:]
    return codigo
```

## Horimeter hours calculation logic

The correct calculation for hours worked in a period:

1. Get all readings for the equipment, sorted by date and horimeter value, filtering out `None` values.
2. Filter readings within the period `[data_inicio, data_fim]`.
3. Find the first and last DATE that have readings:
   - If **multiple dates**: início = first reading of the first date, fim = last reading of the last date.
   - If **single date**: início = last reading of the previous date (because the equipment started the day at that value), fim = last reading of the date.
4. Hours = fim - início.

```python
def _calc_horas_periodo(leituras, data_inicio, data_fim):
    sorted_leituras = sorted(
        [l for l in leituras if l.horimetro and l.data_abastecimento],
        key=lambda x: (x.data_abastecimento, float(x.horimetro))
    )
    if not sorted_leituras:
        return None, None, None

    # Filter by period
    periodo = [l for l in sorted_leituras]
    if data_inicio: periodo = [l for l in periodo if l.data_abastecimento >= data_inicio]
    if data_fim: periodo = [l for l in periodo if l.data_abastecimento <= data_fim]
    if not periodo: return None, None, None

    primeira_data = periodo[0].data_abastecimento
    ultima_data = periodo[-1].data_abastecimento
    leitura_final = float(periodo[-1].horimetro)

    if primeira_data == ultima_data:
        # Single day: inicio = last reading of previous day
        anterior = None
        for l in reversed(sorted_leituras):
            if l.data_abastecimento < primeira_data:
                anterior = float(l.horimetro); break
        leitura_inicial = anterior if anterior else float(periodo[0].horimetro)
    else:
        # Multiple days: inicio = first reading of first day
        primeiro_dia = [l for l in periodo if l.data_abastecimento == primeira_data]
        leitura_inicial = float(primeiro_dia[0].horimetro)

    horas = leitura_final - leitura_inicial
    return leitura_inicial, leitura_final, horas
```

## Horimeter ordering: always include hora_abastecimento

**Critical for correct calculation**: all horimeter queries must ORDER BY `data_abastecimento`, `hora_abastecimento`, `horimetro` — in that order. Without `hora_abastecimento`, two readings on the same day (e.g. 08:00 and 14:30) can be in the wrong sequence, breaking the hours-worked calculation. Update all 3 query locations:

1. `dashboard_horimetros()` — `select(HorimeterRecord).order_by(HorimeterRecord.equipamento_id, HorimeterRecord.data_abastecimento, HorimeterRecord.hora_abastecimento, HorimeterRecord.horimetro)`
2. `grafico_horimetros()` — same pattern
3. `get_equipamento_leituras()` — `query.order_by(HorimeterRecord.data_abastecimento, HorimeterRecord.hora_abastecimento, HorimeterRecord.horimetro)`

## Zerar e recriar um backend module

When the user says "remove tudo e recrie do zero" for a module:

1. **Mapear** todas as referências: `search_files(\"ModelName\", output_mode=\"files_only\")` + `grep -rn 'ModelName\\|table_name'` para achar models, routers, services, schemas, tests, config, importers.
2. **Remover** arquivos antigos (routers, services, tests, migrations, CSV data).
3. **Consertar** a cadeia de migrations (ver "Alembic migration chain repair" acima).
4. **Limpar** referências em arquivos que ficam: `main.py` (import + router), `models.py`, `schemas.py`, `config.py`, `importer.py`, services que consultam a tabela, testes.
5. **Criar** novo modelo, service, router com os campos e endpoints exatos.
6. **Criar** migration nova apontando para o head atual.
7. **Criar** a tabela nos DBs de dev (PostgreSQL: rodar container, Alembic executa no startup; SQLite: CREATE TABLE manual).
8. **Reconstruir** Docker se houver novas dependências pip.
9. **Testar** com dados reais da planilha, nunca com dados fictícios.

## Equipment identifier rule

For the current system direction, do not use `TAG` as a user-facing equipment field.

Use these identifiers instead:

1. `Código` / `codigo_principal` as the primary equipment identifier.
2. `Código DB` / `codigo_cliente` for client/DB code.
3. `Codigo GRM` / `cbm_grm` preserved when present.

Apply this across:

- import mapping;
- create/edit forms;
- list cards;
- detail sections;
- dashboard labels;
- search placeholders;
- OS/equipment labels;
- validation/read-model logic.

If legacy code still has internal `tag` columns/computed fields, hide them from the user and avoid populating them during current spreadsheet sync unless Ryan explicitly asks to bring TAG back.

## Operational workflow hardening (spreadsheet imports, state machines, numbering)

Reusable rules extracted from the 2026-08-31 Backlog audit→fix pass. Full concrete
detail: `references/backlog-workflow-hardening.md`.

1. **Audit against the live DB, not report/prose.** "Was not imported" is a claim
   you verify via `importacao_historico` / `backlog_staging.status_revisao='PROMOVIDO'`,
   not by trusting a stale report. A legacy test asserting empty staging breaks by
   design once real staging exists — reconcile the data decision and the test.
2. **Preserve source fields on promotion.** Copy the sheet's event date to the
   parent `data_identificacao`, and copy application date + observation + derived
   status into the child. Dropping them corrupts age buckets, "mais de 30 dias"
   and completion state.
3. **Promote only complete rows.** An import row with `SEM_ITEM`/`SEM_TIPO` must
   not fall through to a default `PECA` with a fabricated name; block it in
   `_is_promotable`, keying off the staging `mensagens_validacao`.
4. **Preview and UI must share the true resource id.** If a batch-review endpoint
   keys on `staging.id`, the preview must expose that id and the frontend must
   send it — never the human `linha_origem` (works only by coincidence).
5. **Confirmation counts must mirror the backend grouping exactly.** If the
   service groups by `TAG+PROBLEMA+OS`, the dialog must too; part candidates =
   unique peças, not number of lines. User confirms counts they can reproduce.
6. **Replace Python `max+1` sequential numbers with a DB sequence.** Seed a PG
   sequence at the current max via migration, `SELECT nextval(...)` to generate,
   keep a `try/except` fallback for DBs not yet migrated. Race-free anyway.
7. **State machines: reject regression + mutation of final states; freeze
   concluded parents** (no add-item / no transition). Keep a constant SUPPORT
   ORDER and validate monotonic progression.
8. **Generic PATCH is not a backdoor to final states.** Block `situacao`/`etapa`
   final values there and route them through dedicated commands (baixa/cancel);
   require justification for COR changes; validate belongs-to relations. Compare
   enums via `getattr(v,'value',v)` since Pydantic leaves `Enum` objects.
9. **Restrict role by ownership server-side.** A `mecanico` responds only to
   items assigned to them (or self-assign in the same call); hand `role` from the
   JWT into the service.
10. **Require explicit closing inputs.** Baixa needs `data_baixa` + responsável
    (+ observation when any item is cancelled).

## Final response style

Use this compact shape:

```text
Feito.
- Alterado: ...
- Validação: ...
- Dados: ...
```

Keep it under 6 bullets unless there is a blocker or Ryan asks for detail.

## Mobile responsive UI pattern

When adapting maintenance screens for mobile browsers:

1. Convert the sidebar into a fixed off-canvas drawer. Keep a visible `Menu` button in the mobile topbar and a dismissible backdrop; close the drawer when a navigation link is selected.
2. Keep the sticky topbar compact: truncate long breadcrumbs/titles, hide nonessential user metadata, and preserve a minimum 40px touch target for menu/logout/actions.
3. Collapse filter/form grids to one column and keep primary controls at least 42px high.
4. Do not transform wide operational tables into stacked blocks when column comparison matters. Preserve the header and use horizontal scrolling with explicit per-column widths; for the relation table use a mobile minimum width around 2090px and widths such as Tipo 190px, Modelo 210px, Série 180px and Situação 160px.
5. Validate the affected route at HTTP level and run targeted ESLint plus production build. If visual browser automation is unavailable, add a temporary structural check for drawer classes, breakpoint rules, horizontal overflow and column widths.

## UI patterns: sidebar sub-navigation, not page-level tabs

When a section has sub-pages (Dashboard, Gráficos, etc.), do NOT duplicate the navigation as page-level tabs. The sidebar already has the sub-menu. Redundant tabs at the top of the page create visual clutter and confuse which navigation is authoritative.

Exception: if the sidebar does NOT have sub-items (e.g. a single page with internal sections), then page-level tabs are fine.

## Frontend filter/sort patterns

When adding filter controls to a list/dashboard page:

1. **Multi-select with search + dropdown toggle** (both input and dropdown):
   - Render a `<div className="horimetro-multiselect-field">` containing an `<input>` (for search/filtering) and a toggle `<button>` with arrow icon.
   - The input serves dual purpose: typing filters the dropdown options, clicking it opens the dropdown.
   - The arrow button toggles open/close independently.
   - On click outside the dropdown (detected via `mousedown` listener in a `useEffect`), close it.
   - On clicking the main action button (e.g. "Filtrar"), close all dropdowns programmatically.
   - Use a `useRef` per dropdown to detect outside clicks.
   - Use a `[x]DropdownOpen` boolean state per dropdown, and a separate `[x]Search` string state for the input text.
   - The dropdown shows checkboxes rendered inside `<div className="horimetro-multiselect-option">` — the checkbox and its `<span>` label sit side by side (flex with `gap: 8px`). Clicking the div toggles the checkbox.
   - Selected items appear as removable tags/chips below the dropdown.
   - Include a "Limpar filtro" button next to the tags.
   - See CSS classes: `.horimetro-multiselect`, `.horimetro-multiselect-field`, `.horimetro-multiselect-arrow-btn`, `.horimetro-multiselect-arrow`, `.horimetro-multiselect-dropdown`, `.horimetro-multiselect-option`.
   - Example state shape:
     ```tsx
     const [tipoFilter, setTipoFilter] = useState<string[]>([]);
     const [tipoDropdownOpen, setTipoDropdownOpen] = useState(false);
     const tipoDropdownRef = useRef<HTMLDivElement>(null);
     ```
   - Close on outside click pattern:
     ```tsx
     useEffect(() => {
       function handleClick(e: MouseEvent) {
         if (ref.current && !ref.current.contains(e.target as Node)) {
           setOpen(false);
         }
       }
       document.addEventListener('mousedown', handleClick);
       return () => document.removeEventListener('mousedown', handleClick);
     }, []);
     ```
   - Close on "Filtrar" / action button press:
     ```tsx
     function handleFilter() {
       setDropdown1Open(false);
       setDropdown2Open(false);
       void loadDashboard();
     }
     ```
2. **Sort controls**: two compact selects — one for field (código, horas), one for direction (asc/desc). Place them inline in the filter bar, not in a separate toolbar.
3. **Client-side when possible**: if the data is already loaded, do filtering and sorting in the browser (useMemo). Avoid extra API calls.
4. **Date inputs**: use `DateInputBR` (`frontend/app/components/date-input-br.tsx`), not raw `<input type="date">` or `<input type="text">`. This component provides DD/MM/AAAA display, automatic slash insertion, native calendar picker, and error state. See `references/date-input-br.md` for full API.
5. **Date period validation**: every screen with a start/end date pair must validate that `data_inicio <= data_fim` before calling the API. Use `isStartAfterEnd()` from the same module. Create a separate `dataError` state distinct from the general `error` state, and clear it when the user types.
6. **API filter URL construction pitfall**: when building URLs for filter-values endpoints, the base URL may already contain a query string (e.g. `?obra_codigo=010148`). Appending `&busca=...` works for that case, but breaks when the base has NO query string (e.g. `/api/v1/equipamentos/filtros/codigo/valores` becomes `/api/v1/equipamentos/filtros/codigo/valores&busca=` — note `&` instead of `?`). Always detect the existing separator:
   ```tsx
   const base = '/api/v1/equipamentos/filtros/codigo/valores';
   const separator = base.includes('?') ? '&' : '?';
   fetch(`${base}${separator}busca=${encodeURIComponent(search)}`)
   ```

## TypeScript type narrowing: Set<string> with predicate

When filtering `string | null | undefined` values into a `Set<string>`, TypeScript needs a type predicate to infer the narrowed type:

```tsx
// WRONG: Set<string> won't accept nullable values
const tipos = new Set(dashboard.map((d) => d.tipo).filter(Boolean));

// RIGHT: use type predicate + explicit Set<string>
const tipos = new Set<string>(dashboard.map((d) => d.tipo).filter((t): t is string => !!t));
```

The `: t is string` return type tells TypeScript the filter callback narrows from `string | null | undefined` to `string`. Without it, the `Set` constructor resolves to `Set<string | null | undefined>` and the `value` prop on `<option>` rejects it.

## Column chart CSS pattern

Implement a proportional column chart with CSS flexbox, not a charting library:

```css
.grafico-column-container {
  display: flex; align-items: flex-end; gap: 12px;
  min-height: 260px; border-bottom: 2px solid var(--border);
}
.grafico-column-group { flex: 1; display: flex; flex-direction: column; align-items: center; }
.grafico-column-bar-wrapper { flex: 1; width: 100%; display: flex; align-items: flex-end; justify-content: center; }
.grafico-column-bar { width: 60%; max-width: 80px; border-radius: 6px 6px 0 0; transition: height .4s; }
.grafico-column-bar.atingiu-meta { background: linear-gradient(180deg, #28a745, #1e7e34); }
.grafico-column-bar.abaixo-meta { background: linear-gradient(180deg, #dc3545, #a71d2a); }
```

The column height is set via inline `style={{ height: \`${pct}%\` }}` where `pct = (itemValue / maxValue) * 100`. A dashed meta line is positioned absolutely with `bottom: ${(meta / maxValue) * 100}%`.

## Horimeter ABAST import behavior rules

See `references/horimeter-import-behavior.md` for the full domain reference covering the refinements from this session:

1. **Skip records without matching equipment**: if `lookup.get(frota.upper())` returns `None`, call `nao_encontrados += 1; continue` — do NOT add the record.
2. **Fix `linha_origem`**: use `row_idx + 4` (data starts at spreadsheet row 4) instead of `ignorados + len(records) + 1`.
3. **Clean up temp file**: after `import_abast_spreadsheet()` returns, remove the temp file with `os.remove(tmp_path)` wrapped in `try/except OSError`.
4. **Unique constraint**: table must have UNIQUE on `(protheus, data_abastecimento, horimetro)` to prevent duplicate re-imports.
5. **Skip existing records on re-import**: if a record with the same `(equipamento_id, data_abastecimento, horimetro)` already exists, skip it during import. This prevents duplicates across different import formats (xlsx, csv-like, xml). Query before inserting:
   ```python
   existing = db.scalar(
       select(HorimeterRecord).where(and_(
           HorimeterRecord.equipamento_id == equip_id,
           HorimeterRecord.data_abastecimento == data_abast,
           HorimeterRecord.horimetro == float(horimetro_val),
       ))
   )
   if existing is not None:
       ignorados += 1
       continue
   ```

6. **IntegrityError fallback with savepoints**: if the bulk `db.commit()` fails (e.g., another session inserted between the check and commit), fall back to one-record-at-a-time using savepoints:
   ```python
   try:
       db.commit()
   except IntegrityError:
       db.rollback()
       importados = 0
       for record in records:
           try:
               with db.begin_nested():
                   db.add(record)
               importados += 1
           except IntegrityError:
               ignorados += 1
       db.commit()
   ```

7. **Multi-format import support**: the system now supports 3 formats plus CSV:
   - `.xlsx` normal (colunas separadas) — detecta cabeçalho por palavras-chave
   - `.xlsx` CSV-like (1 coluna com vírgulas, estilo scqlq240) — detecta por `len(row)==1, ',' in row[0]`
   - `.xml` Spreadsheet XML 2003 (estilo edapp) — detecta por extensão, usa `ElementTree`
   - `.csv` plano (vírgulas) — detecta por extensão, usa `csv.reader` com fallback de encoding

8. **Date normalization**: `_format_date()` must normalize ALL date formats to `YYYY-MM-DD`:
   - `DD/MM/AAAA` → `YYYY-MM-DD` (via regex)
   - `2026-08-20T00:00:00.000` → `2026-08-20` (truncate ISO datetime)
   - Without this, the same record from CSV-like (date `20/08/2026`) and XML (date `2026-08-20T00:00:00.000`) would be stored as different strings.

9. **CSV encoding fallback**: CSV files exported from legacy Windows systems may use `latin-1` encoding, not UTF-8. The `_get_rows_from_csv()` function must try `utf-8-sig` first, then fall back to `latin-1`:

   ```python
   def _get_rows_from_csv(filepath: str) -> list[tuple]:
       import csv
       all_rows = None
       for enc in ('utf-8-sig', 'latin-1'):
           try:
               with open(filepath, newline='', encoding=enc) as f:
                   reader = csv.reader(f)
                   all_rows = list(reader)
               break
           except (UnicodeDecodeError, UnicodeError):
               continue
       if all_rows is None:
           all_rows = []
       # Find header row with 'Frota'...
   ```

   **Pitfall**: Files from the OneDrive-synced "Sis. Manutenção" folder with accented characters (e.g. `HIDRÁULICA` encoded as `HIDR\xc1ULICA`) will fail with `utf-8-sig` and need the `latin-1` fallback.

10. **CSV row isolation pitfall**: When a `.csv` file is actually a 1-column quoted CSV (the entire row is a single quoted field like `"010148,""000000000036829"",""3413058""..."`), the `csv.reader` returns 1 column instead of 27. The `_get_rows_from_csv` function must detect this:

    ```python
    for row in all_rows[data_start:]:
        if len(row) == 1 and row[0]:
            row = tuple(_parse_csv_row(row[0]))
        else:
            row = tuple(row)
        result.append(row)
    ```

11. **Dashboard card with último horímetro**: Add `ultimo_horimetro` and `ultima_data_horimetro` fields to the API response:

    ```python
    # In dashboard_horimetros():
    ultimo_registro = leituras[-1] if leituras else None
    ultimo_horimetro = float(ultimo_registro.horimetro) if ultimo_registro and ultimo_registro.horimetro else None
    ultima_data_horimetro = ultimo_registro.data_abastecimento if ultimo_registro else None

    result.append({
        # ...existing fields...
        'ultimo_horimetro': ultimo_horimetro,
        'ultima_data_horimetro': ultima_data_horimetro,
    })
    ```

    On the frontend card:
    ```tsx
    <div className="horimetro-horas">
      <span className="horimetro-ultimo-horimetro">{formatValue(item.ultimo_horimetro)}</span>
      <span className="horimetro-horas-label">último horímetro</span>
    </div>
    <div className="horimetro-horas">
      <span className="horimetro-horas-value">{formatValue(item.horas_trabalhadas)}h</span>
      <span className="horimetro-horas-label">no período</span>
    </div>
    ```

    **Pitfall**: `ultimo_horimetro` comes from the LAST overall reading (not filtered by period), so it shows the latest equipment reading regardless of the user's date filter. Hours-worked is still calculated within the filtered period.

12. **Dashboard card: no protheus code**: Ryan wants the dashboard cards to show only the equipment code (maior, 18px), description, último horímetro, and hours. Do NOT show `protheus`. Remove `<span className="horimetro-protheus">` from the card.

13. **Dashboard card: no progress bar**: Ryan explicitly asked to remove the progress bar and percentage from the fleet-style cards. The cards should show only: icon, code, type, último horímetro, hours worked with trend arrow (↑/—/↓). Do NOT add a bar/percentage unless Ryan explicitly asks for a specific metric.

14. **Fleet icons integrated into existing dashboard page**: The fleet monitor functionality (SVG icons per equipment type, trend arrows) is merged DIRECTLY into `/equipamentos/horimetros` — not on a separate `/monitoramento` page. The `FleetMonitorCard` component replaces the old plain cards. It receives data from the existing `dashboard_horimetros()` API endpoint (augmented with `ultimo_horimetro`), NOT from a separate `fleet_monitor_data()` endpoint for the main dashboard. The separate `/monitoramento` route was created and then removed.

    File structure:
    - `frontend/app/components/fleet-monitor-card.tsx` — reusable card (accepts `data: FleetCardData` + optional `href`)
    - `frontend/app/components/fleet-icons.tsx` — 10 SVG icon components for equipment types
    - `frontend/app/lib/fleet-utils.ts` — `getIconByTipo()`, `getTendencia()`, `getStatusTendencia()`

    Integration in the dashboard page:
    ```tsx
    import FleetMonitorCard from '../../components/fleet-monitor-card';
    import { getTendencia } from '../../lib/fleet-utils';

    <FleetMonitorCard
      key={item.equipamento_id}
      data={{
        id: item.equipamento_id,
        codigo: item.codigo,
        tipo: item.tipo,
        descricao: item.descricao,
        ultimo_horimetro: item.ultimo_horimetro,
        horas_trabalhadas: item.horas_trabalhadas,
        tendencia: getTendencia(item.ultimo_horimetro, item.primeira_leitura),
      }}
      href={`/equipamentos/horimetros/${item.equipamento_id}`}
    />
    ```

    CSS grid for the cards:
    ```css
    .fleet-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr)); gap: 14px; }
    .fleet-card { background: #fff; border: 1px solid var(--color-border); border-radius: var(--radius-lg); box-shadow: var(--shadow-sm); padding: 14px; display: flex; flex-direction: column; gap: 10px; }
    .fleet-card:hover { box-shadow: var(--shadow-md); transform: translateY(-1px); }
    ```
    Trend indicator rules: `up` = green (Em operação), `down` = red (Alerta), `neutral` = gray (Parado).

15. **Equipment detail: remove hero/summary panel**: Ryan wants the equipment detail page (`/equipamentos/[id]`) to show ONLY the tab bar and tab content. The hero panel at the top (codigo_principal, chave_ativo, empresa, localizacao, modalidade_posse grid) must be removed. The fields are still visible inside the "Dados Equipamento" tab.

    Before removal, the hero panel was:
    ```tsx
    <div className="detail-hero-panel">
      <h2>{principal}</h2>
      <p>{equipamento} • {marca} {modelo}</p>
      <div className="detail-meta-grid">
        <span>Codigo Protheus</span><strong>{codigo_principal}</strong>
        <span>Código DB</span><strong>{codigo_cliente}</strong>
        <span>Empresa</span><strong>{empresa}</strong>
        <span>Localização</span><strong>{localizacao}</strong>
        <span>Posse</span><strong>{modalidade_posse}</strong>
      </div>
    </div>
    ```

    After: page starts directly with the `<div className="card">` containing the tab bar. The `principal` useMemo (used only in the delete confirmation dialog) is kept.

## Filter dropdown troubleshooting and implementation

When a column filter loads slowly or shows no values, trace the complete path before changing UI timing: column key → frontend endpoint field → query parameters → backend allowlist/read model → response race handling.

Required rules:

1. Keep frontend display keys and API keys explicit. For example, the UI column `posse` maps to the API field `modalidade_posse`; never send the display alias to an allowlisted backend endpoint.
2. The filter-values endpoint must receive the same scope as the list (`origem_aba`, `modalidade_posse`, or worksite) so it does not scan and return unrelated master values.
3. Server-side search must be wired from the dropdown input to the debounced request. A local search over the first page/first 200 values is incomplete and makes valid values appear missing.
4. Cancel previous filter-value requests with `AbortController`, and associate returned values with a request key such as source + column + search text. Ignore stale responses after the user changes columns or search terms.
5. Render a loading/empty state while the response for the current request key is pending; do not display values from the previous column.
6. Include a targeted smoke test that opens every filter menu, confirms the menu is visible/on top, and exercises at least one aliased field such as POSSE.

### Spreadsheet filter field contract

For every visible table column, validate all three contracts together before declaring its filter complete:

- value endpoint allowlist (`EXCEL_FILTER_FIELDS`);
- read-model value extraction (`_filter_item_value`), including grouped JSON fallbacks such as `cadastro_dados` and `mobilizacao_dados`;
- list endpoint query parameter and `field_filters` application.

Display aliases commonly need explicit mappings: `posse` → `modalidade_posse` and `mobilizacao` → `localizacao`/grouped mobilization data. Add `serie`, `ano`, and `capacidade` to both the values endpoint and the list query contract; adding them only to the dropdown makes the menu appear to work while the table remains unfiltered.

An empty successful result is not a loading state. Pass an explicit `valuesLoading`/request-key state to the dropdown so a real zero-value field renders `Nenhum valor disponível`, while network/422 failures do not remain stuck on `Carregando valores...`.

See `references/filter-loading-debugging.md` for the failure signatures and verification recipe.

## ExcelFilterMenu component

See `references/excel-filter-menu.md` for the full component API and behavior rules. Key patterns:
- Ryan wants ONLY: sort A-Z/Z-A, Limpar Filtro, search input, checkbox list, OK/Cancel
- Removed: sort by color, filter by color, filter by text, display sheet mode
- A-Z/Z-A sorts immediately and closes the menu
- OK applies filter selection + pending sort, then closes
- Cancel/Escape/clique fora discards changes
- Checkboxes must filter by the search input in real-time (client-side)
- API filter values are fetched on open via debounced search

## Horimeter history and editing page

When Ryan asks for a page to view/edit horimeter readings per equipment:

### Backend

1. **Migration**: add `editado_manualmente` column (Boolean, default false) to `horimetros` table. Migration `0018`.
2. **Model field**:
   ```python
   editado_manualmente: Mapped[bool] = mapped_column(Boolean, default=False, server_default=false())
   ```
3. **Service function** `get_equipamento_leituras(db, equipamento_id)` — returns all readings for one equipment, ordered by date+horimeter, with `editado_manualmente` flag.
4. **Service function** `update_leituras(db, records_data)` — accepts a list of `{id, data_abastecimento, hora_abastecimento, horimetro, quantidade_litros, os_lubrificacao}`. Sets `editado_manualmente = True` on every updated record.
5. **Endpoints**:
   - `GET /api/v1/horimetros/equipamento/{equipamento_id}` → history
   - `PUT /api/v1/horimetros/atualizar` → bulk update (body: `[{id, field, ...}]`)

### Frontend

Create a page at `frontend/app/equipamentos/horimetros/[id]/page.tsx`:

- **Read-only by default**: data is displayed as formatted text, not inputs. A "Editar registros" button switches to edit mode.
- **Edit mode**: when active, each row's fields become `<input>` elements. A "Cancelar" button discards changes and returns to read-only mode.
- **Change tracking**: `dados` state (Record<number, Partial<Leitura>>) + `editados` set. Only records with detected changes are sent to the API.
- **Save**: "Salvar N alteração(ões)" button calls `PUT /api/v1/horimetros/atualizar`. After save, returns to read-only mode and reloads data.
- Each row has: Data, Hora, Horímetro, Quant. (L), OS Lub., Origem (read-only), Editado (badge)
- Highlight edited rows with `.row-edited` class (yellow background + warning border)  
- Filter panel: DateInputBR for data início/fim, text search field, "Filtrar" and "Limpar" buttons
- Link from dashboard cards: card `<Link>` → `href={/equipamentos/horimetros/${item.equipamento_id}}`

## Equipment detail page with per-tab editing

When Ryan asks to refine the equipment detail page (`/equipamentos/[id]`), implement per-tab editing with independent edit/save per section:

### Tab layout

The page has 4 tabs, each with its own JSON data field in the equipment model:

| Tab | `dataKey` | Fields |
|-----|-----------|--------|
| Dados Equipamento | `cadastro_dados` | CÓDIGO, CÓDIGO CLIENTE, TIPO, MARCA, etc. |
| Mobilização | `mobilizacao_dados` | DATA CHEGADA NA OBRA, HORÍMETRO DIARIO, etc. |
| Desmobilização | `desmobilizacao_dados` | DATA DESMOB CLIENTE, CHECKLIST DESMOB, etc. |
| Gestão Documentos | `gestao_documentos_dados` | CIV/CIPP, CRONOTACOGRAFO, TAG DB, etc. |

### Backend changes

1. **Schema**: `EquipmentUpdate` must include `gestao_documentos_dados` field:
   ```python
   gestao_documentos_dados: dict[str, str | None] | None = None
   ```
2. **DELETE endpoint**: `DELETE /api/v1/equipamentos/{id}` — deletes the equipment and returns `{mensagem: '...'}`. Include 404 handling.

### Frontend pattern

```tsx
const [activeTab, setActiveTab] = useState<TabKey>('dados');
const [editing, setEditing] = useState(false);
const [editForm, setEditForm] = useState<Record<string, string>>({});

const currentTab = tabs.find((t) => t.key === activeTab)!;

function entrarEdicao() {
  const data = equipment[currentTab.dataKey] || {};
  setEditForm(buildJsonForm(data, currentTab));
  setEditing(true);
}

async function salvar() {
  const payload: Record<string, unknown> = {};
  payload[currentTab.dataKey] = normalizeJsonForm(editForm);
  const r = await fetch(`/api/v1/equipamentos/${id}`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  const updated = await r.json();
  setEquipment(updated);
  setEditing(false);
}
```

**Key rules:**
- Each tab has its own **"Editar [Nome da Aba]"** button at the top
- When editing, the form renders ONLY the fields for that tab's JSON data
- The `buildJsonForm()` function creates a form from the tab's `fields` + any extra keys in the JSON that aren't mapped
- Save sends `PATCH /api/v1/equipamentos/{id}` with only the tab's dataKey
- A **"Excluir Equipamento"** button (`.danger-button` class) sits next to the edit button
- Exclude button: `window.confirm()` → `DELETE /api/v1/equipamentos/{id}` → `router.push('/equipamentos/base-planilha')`
- CSS: `.danger-button` — red border, white background, red text on hover

### `buildJsonForm` helper

```typescript
function buildJsonForm(
  data: Record<string, string | null> | null | undefined,
  tab: TabInfo
): Record<string, string> {
  const usedKeys = new Set(tab.fields.flatMap((f) => f.keys));
  const base = Object.fromEntries(
    tab.fields.map((f) => [f.label, String(findFieldValue(data, f.keys) || '')])
  );
  const extra = Object.entries(data || {})
    .filter(([k]) => !usedKeys.has(k))
    .map(([k, val]) => [k, String(val || '')]);
  return { ...base, ...Object.fromEntries(extra) };
}
```

## Executing an approved implementation plan by background subagents (no Git)

When Ryan approves an implementation plan and asks for "subagents, uma tarefa por vez, com revisão" but forbids Git (his default), the controller loop is: hand-extract each `### Tarefa N:` brief (the `task-brief` script only matches English `### Task N`), backup edited files 700/600, dispatch implementer → dispatch independent reviewer (conformidade+qualidade) → fix Critical/Important → re-review → ledger line. Keep a shared `.superpowers/sdd/progress.md` as the recovery map. Full protocol, shared-ledger duplicate pitfall (implementers append their own lines), out-of-scope-change adjudication, and DB-safety rules are in `references/subagent-plan-execution-no-git.md`.

## Referências

- `references/backlog-workflow-hardening.md` — correções testadas do audit 2026-08-31 do Backlog (preservação de datas/status em importação, contrato de id da prévia, contagens alinhadas, reuso/conflito de peças, state machine de itens, PATCH protegido, atribuição de mecânico, baixa completa, sequence de número BLG) e a lição de auditar contra o banco ao invés de reports.
- `references/horimeter-domain.md` — domínio de horímetros/abastecimento: estrutura da planilha ABAST, modelo, endpoints, regra de cálculo de horas, histórico e edição.
- `references/horimeter-import-behavior.md` — regras de importação da ABAST (skip órfãos, linha_origem, limpeza temp, unique constraint, skip editados manualmente).
- `references/excel-filter-menu.md` — componente ExcelFilterMenu: props, integração no cabeçalho, comportamento de cada item, pitfall da URL de busca.
- `references/fleet-monitor.md` — monitoramento de frota: FleetMonitorCard, FleetIcon, fleet-utils, mapeamento de ícones por tipo de equipamento, tendência (up/neutral/down). NOTA: integrado em `/equipamentos/horimetros`, não em página separada `/monitoramento`.
- `references/date-input-br.md` — componente DateInputBR (DD/MM/AAAA, picker nativo, validação de período).
- `references/xlsm-export-pattern.md` — exportação de .xlsm com openpyxl em FastAPI: criação do workbook, cabeçalhos estilizados, auto-width, StreamingResponse, pitfalls (wb.active None, @router.get vs @router.post).