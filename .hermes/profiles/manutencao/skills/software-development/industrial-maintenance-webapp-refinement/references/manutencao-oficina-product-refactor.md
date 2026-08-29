# Session reference — Manutenção Oficina product refactor

This reference captures reusable details from a successful maintenance/PCM equipment web-app refactor. Use it as an example, not as a hard-coded recipe.

## Context

Stack:

- FastAPI;
- SQLAlchemy;
- PostgreSQL;
- Next.js App Router/Turbopack frontend;
- Docker containers for backend/frontend/database.

Project goal:

- turn a spreadsheet-driven equipment list into a cohesive industrial maintenance/PCM product;
- keep real data only;
- preserve equipment import, TAG, plate, current-code, quality, consolidation, and validation rules;
- avoid direct ERP/Protheus integration in the first phase.

## Effective sequence

1. Load relevant frontend/debug/quality skills.
2. Audit frontend files: `package.json`, `app/layout.tsx`, root page, equipment list/detail components, global CSS, route directories.
3. Audit backend API/model files: `main.py`, equipment router, quality router, schemas, models, tests.
4. Create required docs before/while coding:
   - diagnostic;
   - design system;
   - indicator dictionary;
   - frontend architecture;
   - interface changes.
5. Add a dashboard endpoint only after confirming there is no equivalent existing endpoint.
6. Centralize styles into token/layout/component/table/dashboard/responsive CSS files.
7. Wrap pages with an AppShell instead of repeating navigation inside every page.
8. Replace root redirect/404 with a real dashboard using real API data.
9. Refactor the equipment list to use server-side pagination and query params.
10. Refactor detail into tabs, with explicit empty states for missing maintenance/OS/preventive/document modules.
11. Recreate quality dashboard only if it is a coherent product module using real API data.
12. Validate with tests, lint, build, HTTP probes, browser, and console.

## Example files created in the session

```text
backend/app/routers/dashboard.py
backend/tests/test_dashboard_api.py
frontend/styles/tokens.css
frontend/styles/layout.css
frontend/styles/components.css
frontend/styles/tables.css
frontend/styles/dashboard.css
frontend/styles/responsive.css
frontend/app/components/app-shell.tsx
frontend/app/components/ui.tsx
frontend/app/dashboard/dashboard-overview.tsx
frontend/app/qualidade-dados/page.tsx
frontend/app/qualidade-dados/quality-dashboard.tsx
docs/diagnostico_interface_atual.md
docs/design_system.md
docs/dicionario_indicadores.md
docs/arquitetura_frontend.md
docs/alteracoes_interface.md
```

## Validation evidence pattern

Canonical checks used:

```bash
docker exec manutencao-oficina-backend pytest -q
docker exec manutencao-oficina-frontend npm run lint
docker exec manutencao-oficina-frontend npm run build
```

HTTP/browser checks used:

```text
/ -> 200
/equipamentos/base-planilha?q=TE-125 -> 200
/qualidade-dados -> 200
/equipamentos/124 -> 200
/api/v1/dashboard/resumo -> 200
```

Ad-hoc verification scripts used `/tmp/hermes-verify-*` and were deleted after execution.

## Pitfalls discovered

- When root `/` is changed from redirect to a real dashboard, HTTP 200 alone is not enough. Verify the source imports and endpoint wiring, because pre-rendered/streamed HTML can obscure client-rendered content in simple grep checks.
- If a backend router is added while the container is already running, restart the backend before expecting the new route to appear.
- Reintroducing `Qualidade de Dados` after a previous removal is acceptable only when it returns as a coherent product dashboard and not as the confusing old screen.
- Do not link quality raw inconsistency rows directly to `/equipamentos/{entidade_id}` unless `entidade_id` is actually an equipment ID. If the raw quality entity id may refer to another table/model, link through a stable field such as `codigo_atual` search instead.
