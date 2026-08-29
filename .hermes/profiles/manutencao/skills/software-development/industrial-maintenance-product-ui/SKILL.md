---
name: industrial-maintenance-product-ui
description: Use for PCM/equipment maintenance web UI refactors.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [maintenance, pcm, cmms, frontend, ux, equipment, data-quality]
---

# Industrial Maintenance Product UI

## Trigger

Use this skill when Ryan asks to design, refactor, validate, or improve a web system for maintenance, PCM, workshop operations, equipment management, asset validation, spreadsheet imports, dashboards, or data quality.

## Core principles

1. Understand the operational flow before changing technology or database state.
2. Use real API/database data. Do not create permanent fake indicators or fake maintenance records.
3. Do not alter the database just to make the interface look clean.
4. Preserve business rules for TAG, plate, current code, consolidation, validation and data quality.
5. Separate technical status from user-facing UX labels.
6. Prefer progressive refactors: document, centralize design tokens, create shell/components, then refactor high-value pages.
7. Verify with real commands and browser/API evidence before claiming completion.

## Workflow

1. Audit first:
   - frontend framework;
   - routes/pages;
   - components;
   - CSS/design system;
   - API endpoints consumed;
   - backend endpoints available;
   - schemas/models;
   - existing tests.
2. Create/update docs before major UI work:
   - `docs/diagnostico_interface_atual.md`;
   - `docs/design_system.md`;
   - `docs/dicionario_indicadores.md`;
   - `docs/arquitetura_frontend.md`;
   - `docs/alteracoes_interface.md`.
3. Build a coherent product shell:
   - sidebar;
   - header;
   - breadcrumb;
   - main content area;
   - responsive layout;
   - modules not implemented must be hidden or clearly labeled `Em desenvolvimento`.
4. Centralize design tokens:
   - colors;
   - spacing;
   - radius;
   - shadows;
   - status/severity colors;
   - typography hierarchy.
5. Use management by exception:
   - show what needs review/correction;
   - sort by severity/impact;
   - make every exception actionable.
6. For equipment lists:
   - avoid browser-side bulk loads like `limit=5000` as UI default;
   - use server-side pagination/search/filtering;
   - offer table and card modes when useful;
   - keep default columns focused.
7. For equipment detail:
   - present equipment as the central entity;
   - use tabs/sections: overview, identification, edit, maintenance, quality, history, origin;
   - empty future modules must explain that there is no real data yet.

## Editing equipment

When the user asks for the option to edit equipment:

1. Check whether the API already has an update endpoint such as `PATCH /api/v1/equipamentos/{id}`.
2. Reuse the existing contract before creating a new endpoint.
3. Add a clear `Editar equipamento` action in the equipment detail header.
4. Add an `Editar` tab/section with a controlled form.
5. Only expose fields allowed by the backend update schema.
6. Do not expose calculated/derived fields as editable, such as current code, suggested TAG, quality score, inferred classification or consolidation status.
7. After saving, reload/update local state and show a success/error message.
8. Provide a path back to validation/data-quality review.
9. Verify by applying a temporary edit to a safe field and restoring the original value immediately.

See `references/industrial-maintenance-ux-editing.md` for a concrete pattern.

## Status and pending-label pitfall

If Ryan says “não deixe nada como pendente” or similar:

- Do not automatically mass-mark every record as `validado` just to make the UI cleaner.
- First determine whether `pendente` is a technical workflow status required by the API/tests.
- Prefer remapping the visual label to an operational phrase like `Em revisão` while preserving the technical status.
- Remove user-facing actions like `Voltar para pendente` unless explicitly needed.
- Keep quality issues visible as `itens de revisão`, `itens cadastrais` or `fila de saneamento`, not as abandoned pending work.
- If the user explicitly asks to change all database records, treat it as a separate destructive/operational decision and verify scope first.

## Spreadsheet-faithful equipment UI refactors

When Ryan asks for equipment screens to match the spreadsheet/base fields:

1. Treat the spreadsheet-visible fields as the user-facing source of truth for labels and columns.
2. Prefer neutral operational labels over internal computed names:
   - `codigo_principal` / computed current code shown to the user as `Código Protheus` when that is how Ryan names it in the base;
   - `codigo_cliente` shown as `Código DB` when Ryan says the spreadsheet uses DB/client code.
3. If Ryan asks to remove quality/validation/origin wording, remove both visible text and navigation affordances:
   - metric cards and badges;
   - table columns;
   - tabs such as `Qualidade de Dados` and `Origem dos Dados`;
   - helper copy mentioning cadastro, validação, origem, qualidade, fonte atual or fila de revisão.
4. Keep the API/database rules intact unless Ryan explicitly asks for data-model changes. This is usually a presentation refactor only.
5. For management dashboards, do not backfill fake KPIs. If real OS/preventive/inspection/fuel data is not integrated yet, use module-area cards or neutral entry points instead of fabricated maintenance counts.
6. In equipment detail, the `Identificação` section should list the same base fields as the spreadsheet before adding any inferred/calculated fields.
7. For the `Gestão Equipamentos` listing, Ryan prefers scan-friendly cards over dense cards/tables: show the TAG as the large primary text, show only a small minimum set of summary fields in compact square boxes below it (typically `Codigo Protheus`, `Código DB`, `Placa`, `Modelo`), and keep full spreadsheet/detail fields available only after clicking into the equipment detail.
8. Avoid exposing all spreadsheet columns directly on listing cards. If the screen is for browsing equipment, use detail-on-demand: minimal card summary → click card → full information.
9. In equipment detail `Identificação`, keep the full information there, but use field labels exactly how Ryan wants to read them operationally. Do not expose technical `ID` unless requested. If Ryan asks to simplify grouped spreadsheet labels, prefer the shorter maintenance-facing label while keeping the same data binding, e.g. `TAG / TAG CBM` → `TAG` using `tag_operacional || tag`, and `TAG GRM / Codigo GRM / GRM` → `Codigo GRM` using `cbm_grm`.
10. When Ryan names specific spreadsheet tabs as the source, read those exact tabs and explicitly exclude any similarly named consolidated/summary tab. Example: if the user says to use `Base CB`, `Base CA`, `Base EH`, `Base TE`, `Base Veiculos` and not `Base`, derive UI labels/columns from those five sheets only, then verify that fields unique to `Base` are absent.
11. Preserve spreadsheet header spelling when Ryan asks for fields “conforme na planilha” (`Codigo Protheus` without accent if that is the sheet header, `Código DB` with accent if that is the sheet header). Use grouped labels only when useful for disambiguation; if Ryan later asks for simplified labels, simplify labels without changing the underlying field mapping.

## Adapting external CMMS/OS reference screens

When Ryan provides prints or a live demo of another maintenance/CMMS system, use it as UX inspiration only:

1. Navigate read-only and identify reusable patterns: overview tab, dashboard tab, cards/table toggle, global search, chart panels, quick filters, pagination, and detail sections.
2. Open one representative detail record to understand structure, but do not submit, edit, upload, confirm, delete, or create records in the external system.
3. Translate every pattern into Ryan's current real data contract. Do not invent OS, costs, priorities, attachments, checklist execution, or agenda data because the reference app has them.
4. Prefer safe spreadsheet-backed equivalents for MVP: calculated status charts, filtered summaries, source-origin charts, card/table toggle, and filtered export.
5. Document explicitly what was adapted and what was intentionally deferred.

See `references/service-order-reference-adaptation.md` for the session pattern from adapting Keepfy-style service-order tabs into Ryan's read-only Preventivas module.

## Spreadsheet-source verification pattern

For spreadsheet-faithful refactors, add an ad-hoc verification script under `/tmp/hermes-verify-*` that:

1. Reads the `.xlsx` directly, preferably via the XLSX ZIP XML if `openpyxl` is unavailable.
2. Builds the allowed header set from only the user-specified tabs.
3. Builds a forbidden/header-excluded set from tabs the user explicitly excluded.
4. Verifies changed UI code contains required labels derived from allowed sheets.
5. Verifies changed UI code does not contain labels that are exclusive to excluded sheets.
6. Removes itself after execution.

Pitfall: Next.js pages with client-side data may return sparse static HTML to `urlopen`; do not use raw HTTP body alone to assert dynamic table headers. Use browser/DOM inspection for runtime UI, or code-level assertions plus route-response checks for ad-hoc verification.


## Official CBM Design System & Brand Identity

When designing or updating screens for the Manutenção Oficina / CBM system, adhere strictly to the official CBM design tokens extracted from `CBM_Template_Final 2.pptx`:

- **Primary Colors**: Azul Marinho (`#152663` - authority, sidebars, dark headers), Azul Royal (`#1D4F91` - primary brand CTA, links, borders), Preto (`#1D1D1B` - typography), Branco (`#FFFFFF` - cards/surfaces).
- **Accent Colors**: Verde (`#089967` - success/validated), Azul Turquesa (`#449EA3` - metrics), Laranja (`#F56733` - alert/highlight), Roxo (`#7030A0` - categories).
- **Status & Restriction Semaphore**:
  - Aberta: `#C00000` (Red)
  - Em Andamento / Futura: `#00B0F0` (Cyan Blue)
  - Resolvida / Concluído: `#00B050` (Green)
  - Neutro / Inativo: `#7F7F7F` / `#D9D9D9`
- **Typography Scale (Segoe UI)**:
  - Header / Page Title: 28-40pt
  - KPI Big Number: 40-72pt with Label 14pt UPPERCASE and description 11-14pt
  - Table / Card Titles: 14pt Bold
  - Standard Body: 12-16pt
  - Process Steps (01-04): 14-20pt
- **Layout & Structure**: Clean 16:9 widescreen layout, 4-column KPI cards, zebra-striped data tables with dark navy/royal headers, step indicators, and high contrast.

See `references/cbm-design-system-and-presentation-patterns.md` for complete component tokens.

## Verification gates

Minimum evidence after implementation:

- frontend lint;
- frontend build;
- backend tests when API contracts are touched;
- HTTP checks for changed routes;
- browser QA for primary flows;
- console check for JS errors;
- ad-hoc verification scripts should use `/tmp/hermes-verify-*`, verify both removed and added user-facing text, hit changed HTTP routes when a server is available, and remove themselves after execution.

## Final report format

Report directly in Portuguese with:

- what changed;
- files created/altered;
- routes/endpoints affected;
- validation commands and real output;
- browser QA result;
- limitations and intentional non-actions, especially database changes not performed.
