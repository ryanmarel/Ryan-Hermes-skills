---
name: industrial-maintenance-webapp-refinement
description: Use when refining maintenance/PCM equipment web apps.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [software-development, frontend, ux, industrial, maintenance, pcm, dashboard]
---

# Industrial Maintenance Webapp Refinement

Use this skill when Ryan asks to reform, improve, redesign, or validate a web system for oficina/manutenção/PCM/equipment management. The goal is not visual polish only: improve operational flow, decision-making, quality-control work queues, and equipment-centric navigation using real data.

## Core principles

1. Start by auditing the current system before editing files:
   - frontend framework, routes, layouts, components, CSS, JS/TS structure;
   - API endpoints consumed by the frontend;
   - backend routers/schemas/models that expose equipment, quality, validation, imports, maintenance, horimeters, preventives, etc.;
   - tests and build commands available in the project/container.
2. Do not invent permanent fake operational data. If maintenance/OS/preventives/documents are not backed by real endpoints, show a clear empty/not-yet-integrated state.
3. Do not alter the database for visual/UX work unless the user explicitly approves a data/model change.
4. Preserve validated business rules, especially equipment TAG, operational TAG, plate, current code, suggested TAG, cadastral quality, consolidation, validation, raw records, and spreadsheet import rules.
5. Implement progressively: documentation/audit → design system → shell/layout → list/detail/dashboard → quality gates.
6. For Ryan, keep the product industrial/professional: avoid generic AI-template visuals, landing-page style, excessive colors, or a random pile of cards.

## Required diagnostic documents

When the user asks for a broad reformulation, create/update project docs before or alongside implementation:

- `docs/diagnostico_interface_atual.md` — structure, UX/UI problems, existing functionality, available data, refactor plan.
- `docs/design_system.md` — tokens, component standards, status/severity semantics.
- `docs/dicionario_indicadores.md` — each KPI name, objective, formula, source, filters, refresh cadence, limitations.
- `docs/arquitetura_frontend.md` — layout/components/routes/API contracts/responsiveness/accessibility.
- `docs/alteracoes_interface.md` — what changed, files touched, endpoints, validations, limitations.

If the project is linked to Ryan's Obsidian maintenance vault, also write a concise development note in the project `Desenvolvimento/` folder.

## Design system approach

Centralize tokens and reusable styles instead of scattering colors in components.

Preferred structure when compatible with the project:

```text
frontend/styles/tokens.css
frontend/styles/layout.css
frontend/styles/components.css
frontend/styles/tables.css
frontend/styles/dashboard.css
frontend/styles/responsive.css
```

Minimum token groups:

- `--color-primary`, `--color-primary-hover`, `--color-success`, `--color-warning`, `--color-danger`, `--color-info`;
- `--color-background`, `--color-surface`, `--color-border`, `--color-text`, `--color-text-muted`;
- `--shadow-sm`, `--shadow-md`;
- `--radius-sm`, `--radius-md`, `--radius-lg`;
- `--spacing-xs`, `--spacing-sm`, `--spacing-md`, `--spacing-lg`.

Use color + text for every status. Never rely only on color.

## Product layout pattern

Prefer an `AppShell` with:

- sidebar navigation;
- top header;
- breadcrumb/current page title;
- global search entry point;
- responsive main content area.

Do not show future modules as fully functional. Either hide them or mark them explicitly as `Em desenvolvimento`.

Recommended main implemented entries early:

- Visão Geral;
- Equipamentos;
- Qualidade de Dados.

Recommended future entries with disabled/development state:

- Manutenção;
- Preventivas;
- Ordens de Serviço;
- Inspeções;
- Abastecimentos;
- Horímetros;
- Documentos;
- Materiais;
- Importações;
- Relatórios;
- Configurações.

## Dashboard rules

Use real API-backed indicators. If a requested KPI has no trustworthy source yet, represent it as `Sem dados` with a short explanation instead of inventing numbers.

Good initial dashboard sections:

1. Primary indicators:
   - total equipment;
   - active/not ignored/not duplicate equipment;
   - critical cadastral exceptions;
   - pending validations;
   - cadastral pending items;
   - missing TAG/location/plate when applicable;
   - average quality score.
2. Chart cards using real grouped data:
   - validation status;
   - equipment type;
   - company;
   - location;
   - quality class;
   - pending categories;
   - brand;
   - possession/modality.
3. Exception list ordered by severity/impact, linked back to the equipment list/detail.

A lightweight HTML/CSS chart is acceptable before adding a chart dependency. Add one chart library only when advanced interactivity is needed and after checking existing dependencies.

## Equipment list rules

Avoid loading all equipment into the browser by default. Do not use broad interface defaults such as `limit=5000`.

**Exception — Full pagination (user-requested)**: When the user explicitly requests a "Full" / "Show all" option, use `0` as the sentinel value:
- Backend: `limit: int = 0` com `if limit == 0: limit = 100000`
- Frontend: `pageSizeOptions = [0, 50, 100, 200]`, default = `0`
- Guards: esconder contagem "Mostrando X–Y de Z" e paginação quando `pageSize > 0`
- `normalizeOffset`: proteger contra divisão por zero: `if (total <= 0 || pageSize <= 0) return 0`

Use:

- server-side pagination;
- server-side query/filter parameters already supported by the API;
- URL-reflected filters for shareable state;
- loading, error, empty and filtered-empty states;
- card and table modes.

**Pagination layout pitfalls:**

1. **Table container overflow**: `.relation-table-shell` (or any scrollable table wrapper) must use `overflow: auto` NOT `overflow: visible`. With `visible`, the table content spills out of its container, and the pagination controls appear "in the middle" of the data because the browser doesn't scroll the table container — it scrolls the whole page. With `auto`, the table scrolls within its own `max-height` boundary and the pagination row sits cleanly below it.

2. **"Mostrando X–XX de XX" conditional**: Only render this text when `items.length > 0`. When no items match the filter, the text should not appear at all — showing "Mostrando 0–0 de 0" is confusing. Use:
   ```tsx
   {items.length > 0 && <span>{`Mostrando ${offset + 1}–${Math.min(offset + pageSize, data.total)} de ${data.total}`}</span>}
   ```

3. **Pagination controls inside items block**: The Previous/Page/Next row must be inside the `{items.length > 0 && (...)}` block, NOT outside it. If it's outside, the pagination controls appear even when there are no items (empty state), which is confusing. Use a React Fragment `<></>` to wrap both the table and the pagination row inside the same conditional block.

Card mode should distinguish concepts clearly:

- operational/contractual status;
- cadastral quality;
- validation status;
- maintenance status only when backed by real data.

Table mode should be compact and not display every raw field by default. Typical default columns:

- TAG;
- current code;
- equipment/name;
- type;
- brand/model;
- plate;
- company;
- situation/possession;
- quality;
- validation;
- actions.

## Equipment detail rules

Treat equipment as the central entity. Replace long sequential field dumps with:

- header summary: TAG/code/name/brand/model/status/quality/company/location/actions;
- tabs/sections:
  - Visão Geral;
  - Identificação;
  - Manutenção;
  - Qualidade de Dados;
  - Histórico;
  - Origem dos Dados.

Only show modules with no data as explicit empty states, e.g. `Não existem registros de manutenção para este equipamento.`

Identification tab should group fields:

- identifiers: current code, principal/operational/client codes, bem, frota, TAG, CBM/GRM, plate, serial, asset ID;
- classification: type, brand, model, year, description;
- link/context: company, possession/situation, location.

Quality tab should surface score, class, missing fields, conflicts, suggested TAG, TAG comparison, plate classification/status, source, and validation actions.

## API/backend pattern

Before adding endpoints, inspect existing routers and schemas. Add endpoints only when needed and keep business rules backend-side.

For dashboards, a focused endpoint like `GET /api/v1/dashboard/resumo` can aggregate existing equipment fields without schema changes. It should:

- use real `Equipment` data;
- return `None`/empty arrays for unsupported operational modules;
- expose chart-ready grouped arrays;
- avoid duplicating frontend-only calculations where backend data already carries quality/validation fields.

Add or update tests for new API endpoints.

## Verification gates

For a broad UI/product refactor, verify at least:

```bash
docker exec <backend-container> pytest -q
docker exec <frontend-container> npm run lint
docker exec <frontend-container> npm run build
```

Also run browser/manual validation for:

- `/` dashboard;
- equipment list with a known query such as `TE-125` when present;
- one equipment detail page;
- quality dashboard;
- browser console has no JavaScript errors.

For ad-hoc scripts, use `/tmp/hermes-verify-*`, print objective checks, and remove the script after execution.

## References

- `references/manutencao-oficina-product-refactor.md` — concrete session reference for a FastAPI/Next.js manutenção oficina refactor, including validation commands and pitfalls.

## Common pitfalls

- Do not claim completion just because files were written; run real lint/build/tests/browser checks.
- Do not describe future modules as functional when the data contract does not exist yet.
- Do not remove previously requested functionality without confirming current intent; if reintroducing a removed page like `Qualidade de Dados`, ensure it returns as a coherent product module, not the old confusing screen.
- Do not create a dashboard that mixes operational status with cadastral quality in one ambiguous badge.
- Do not let the root `/` become a 404 after changing routes; it should serve the current primary experience.
