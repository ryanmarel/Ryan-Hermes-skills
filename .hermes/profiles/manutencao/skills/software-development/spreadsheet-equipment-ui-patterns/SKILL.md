---
name: spreadsheet-equipment-ui-patterns
description: Use for Excel-like maintenance equipment UI patterns.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [maintenance, equipment, spreadsheet-ui, filters, manual-entry]
---

# Spreadsheet Equipment UI Patterns

## Trigger

Use when Ryan asks to build or refine equipment screens that should behave like a spreadsheet/Excel view: Relação Equipamentos, equipment master-data grids, high-flow manual entry, ordered equipment detail sections, column filtering, or page-size/full-list controls.

## Ryan-specific UX rules

1. Treat spreadsheet-visible field names as the user-facing labels. Preserve spelling/capitalization the user provides.
2. For detail sections where Ryan gives an exact field list, render those fields in fixed order even if values are empty. Do not omit blank fields with a generic key/value renderer.
3. Keep dense operational tables scan-friendly: rows/columns first, actions at the end of the row, and no extra filter row unless Ryan explicitly asks for one.
4. For Excel-like column filters, put the filter control inside the same header cell as the column name.
5. Column filters should support both:
   - free typing; and
   - selecting from existing values with suggestions narrowing as the user types, e.g. datalist/combobox behavior.
6. Provide one clear `Limpar filtros` action that clears global search and all column filters.
7. If a column filter must apply across the full base, load a bounded full dataset for client-side option/filtering while preserving normal pagination for the unfiltered table.
8. When Ryan points at text like `Mostrando 1–50 de 990` and asks to show more/full, add a visible page-size selector such as `50`, `100`, `200`, `500`, `Full`; keep backend/API safety caps.
9. Treat filter-menu visibility as a viewport problem, not only a `z-index` problem. A menu nested inside an `overflow: auto` table shell can still be clipped or trapped under a sticky-column stacking context even with a large child `z-index`.
10. For robust filter popovers, render the menu through a portal to `document.body`, position it from the trigger button's `getBoundingClientRect()`, clamp it to viewport padding, flip above when there is insufficient space below, and recompute on captured scroll plus resize.
11. Keep every header trigger clickable: give the label `min-width: 0; overflow: hidden; text-overflow: ellipsis`, keep the button `flex: 0 0 auto`, and allocate wider explicit columns for important long labels instead of letting the button spill into the next header.

## Fixed equipment detail groups

### CADASTRO EQUIPAMENTO

- CÓDIGO
- CÓDIGO CLIENTE
- MOBILIZAÇÃO
- TIPO
- MARCA
- MODELO
- PLACA
- SÉRIE
- ANO
- CAPAC.
- SITUAÇÃO
- EMPRESA

### MOBILIZAÇÃO

- DATA CHEGADA NA OBRA
- DATA LIBERAÇÃO CLIENTE
- OBRA ORIGEM
- HORÍMETRO DIARIO
- HORÍMETRO ACUMULADO
- CHECKLIST MOBILIZAÇÃO

### DESMOBILIZAÇÃO

- DATA DESMOB CLIENTE
- DATA SAÍDA
- OBRA DESTINO
- HORÍMETRO DIARIO
- HORÍMETRO ACUMULADO
- CHECKLIST DESMOB
- TELEMETRIA
- DOCUMENTOS / CERTIFICADOS

### GESTÃO DE DOCUMENTOS - DATAS DE VENCIMENTO

- CIV / CIPP
- CRONOTACOGRAFO
- LIQUIDO PENETRANTE
- HIGIENIZAÇÃO TANQUE AGUA POTÁVEL
- LAUDO VASOS DE PRESSÃO
- FUMAÇA PRETA
- SELO DE LIBERAÇÃO
- CHECK LIST VALE
- TAG DB
- TAG POSTO FÁCIL
- SÉRIE RÁDIO
- Proprietário Rádio
- TECNOLOGIA (REMOTA)
- TECNOLOGIA 3D
- OBSERVAÇÕES
- GESTÃO DE DOCUMENTOS

## Verification

For each spreadsheet-like equipment UI change, verify with real browser/Playwright evidence:

1. The expected headers/section labels are visible.
2. Blank fixed fields still render.
3. Column filters narrow rows as the user types.
4. Selectable suggestions/options exist for the filtered column.
5. `Limpar filtros` clears all filters and returns the normal pagination text.
6. Every column-filter button opens with a normal Playwright click; do not use `force: true` to hide a header-overlap defect.
7. Iterate through every filterable column and assert that the menu is fully inside the viewport, is not clipped by an overflow ancestor, and is the topmost element at an internal sample point.
8. For the first, middle, and last columns, inspect screenshots when layout/stacking is part of the request.
9. Lint, typecheck, and build pass.

## References

- `references/filter-popovers-overflow-sticky.md` — portal positioning, overflow/sticky pitfalls, and a Playwright visibility probe for all columns.

## Relationship to other skills

This skill overlaps with `industrial-maintenance-product-ui`, but that skill is user-owned in this profile and not curator-managed. Prefer this skill for Excel-like equipment relation/detail refinements unless Ryan adopts the broader skill for curator updates.
