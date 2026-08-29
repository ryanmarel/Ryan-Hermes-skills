# Maintenance system state review pattern

Use this reference when Ryan asks to "ver todo meu sistema de manutenção Oficina", "ver o que já foi feito", "o que falta", or similar broad health/roadmap review of the maintenance/officina system.

## Goal

Produce a grounded current-state diagnosis, not only a narrative summary. The review should distinguish:

- what is working now;
- what exists only as documentation/schema/placeholder;
- what is backed by live API/database data;
- what is CSV-backed/read-only;
- what still needs process/data-model decisions before implementation.

## Minimum evidence to collect

1. Repository/project state:
   - project path;
   - `git status --short` and current branch;
   - top-level files/modules;
   - relevant docs under `docs/` and `reports/`.

2. Runtime state:
   - Docker containers and health;
   - system URL/port;
   - `/health` response;
   - OpenAPI route list from `/openapi.json` when available.

3. Database/API counts:
   - live API totals for equipment official/list endpoints;
   - dashboard summary endpoint;
   - quality dashboard endpoint;
   - import/raw counts;
   - direct DB counts for key tables when safe/read-only.

4. Source files:
   - seed CSV row/column counts;
   - presence of large RAW consolidated files;
   - whether a module reads CSV directly or reads a DB table.

5. Verification gates:
   - project test script if available;
   - backend tests;
   - frontend lint/build;
   - HTTP 200 checks for primary routes;
   - browser check when available, but do not block the whole review if the browser harness is unavailable; clearly state that visual/browser QA was not completed and rely on HTTP/API/build evidence.

## Important interpretation pitfalls

- Do not collapse multiple data layers into one total. Report legacy/current table totals separately from curated/RAW totals. Example pattern: `equipamentos` may have a small official/current UI count while `ativo` curated and RAW imports have much larger counts.
- If a screen/API is CSV-backed, say so explicitly. A module can be useful for read-only consultation while still not being a real operational DB-backed workflow.
- Empty future-domain tables such as OS, materials, abastecimento or documentos mean the module is not operational yet, even if migrations/models already exist.
- OpenAPI under a frontend proxy may be at `/openapi.json`, not necessarily `/api/v1/openapi.json`.
- Avoid claiming visual QA when only HTTP/static HTML was checked.

## Recommended final structure

Keep the response practical and organized:

1. Validation executed and real outputs.
2. What already exists/works.
3. Main problems/gaps.
4. What still needs to be done, prioritized.
5. Technical adjustment checklist.
6. Clear conclusion with the highest-priority next decision.

## Common high-priority finding in this project class

When the system has both legacy `equipamentos` and curated `ativo`/RAW structures, prioritize source-of-truth alignment before building more modules. Decide whether the official API/UI should read from legacy `equipamentos`, curated `ativo`, or a compatibility read model. Dashboard, equipment listing, detail, quality and future modules should all agree on the same operational source of truth.
