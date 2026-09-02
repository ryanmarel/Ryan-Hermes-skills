---
name: maintenance-frontend-components
description: Build BR-locale components for maintenance web app.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [maintenance, frontend, react, components, forms, brasil, locale, reusable]
    created_by: curator
---

# Maintenance Frontend Components

## Trigger

Use this skill when Ryan asks to create or modify reusable frontend components for the Manutenção Oficina system — form inputs, display widgets, date pickers, masks, filters, or any UI element meant to be shared across pages.

## Core principle

Locale-aware inputs: prefer components that accept/display values in BR format (DD/MM/AAAA, BRL currency, CNPJ/CPF, CEP, phone) but convert internally to the format the API expects (ISO date, numeric without mask, etc.).

## Preferred component patterns

### BR date input (DateInputBR)

**Problem**: `<input type="date">` shows ISO format (YYYY-MM-DD) and doesn't accept DD/MM/AAAA manual entry.

**Solution**: Hybrid component — visible text field in DD/MM/AAAA + hidden native `<input type="date">` triggered by a calendar button.

**Component location**: `frontend/app/components/date-input-br.tsx`

**Props**:
- `value: string` — DD/MM/AAAA
- `onChange: (string) => void` — retorna DD/MM/AAAA
- `label: string` — rótulo acessível
- `placeholder?: string` — default: dd/mm/aaaa

**Exported utilities** (same file, importable by other components):
- `brToIso(value: string): string` — DD/MM/AAAA → YYYY-MM-DD
- `isoToBr(value: string): string` — YYYY-MM-DD → DD/MM/AAAA
- `formatDateBr(value?: string | null): string` — formata qualquer data (ISO, Date, BR) para exibição em DD/MM/AAAA

**CSS** (in `styles/components.css`):
- `.date-input-br-wrapper` — relative container
- `.date-input-br-native` — hidden native picker (sr-only, opacity 0)
- `.date-input-br-field` — flex container for text field + button
- `.date-input-br-button` — absolute positioned calendar icon

**Usage**:
```tsx
import DateInputBR, { formatDateBr } from '@/app/components/date-input-br';

// Input with picker
<DateInputBR value={dataInicio} onChange={setDataInicio} label="Data início" />

// Display only
<span>{formatDateBr(item.data_importacao)}</span>
```

**How the hidden picker works**:
1. An `<input type="date">` is rendered with `aria-hidden`, `tabIndex={-1}`, CSS opacity 0 and clip:rect
2. A `<button>` next to the text field calls `showPicker()` on the hidden input — syncs ISO value first, then opens native calendar
3. When picker value changes, converts ISO→BR and calls `onChange`
4. Text field allows direct typing filtered to digits and `/`
5. The hidden input uses `key={isoValue}` so the `defaultValue` updates when the external value changes

**Pitfalls**:
- `showPicker()` is not supported on Safari mobile; fallback to `focus() + click()`
- The hidden input needs `key={value}` (based on converted ISO) to re-render with updated defaultValue — using `value` prop directly breaks showPicker on some engines
- Component must be `'use client'` (uses state, refs, useEffect)

### Catalog-backed equipment registration

For equipment registration forms, use `select` controls backed by the database catalog endpoints for Tipo, Marca, Modelo and Empresa. Load the catalogs asynchronously with a contextual loading state, show official values in uppercase, clear Modelo when Marca changes, and filter Modelos by the selected manufacturer. Keep free text only for fields that are not catalog-controlled or are operational identifiers.

At the input boundary, uppercase textual values for immediate feedback, but rely on backend normalization for persistence. Show API conflict details next to the form when an identifier is already registered; do not treat duplicate Tipo, Marca, Modelo or Empresa as an error because catalog values are shared across equipment. If the form is a modal or overlay, keep a local form-error state and render the conflict inside that overlay; a page-level error can be hidden behind the modal and is not an acceptable confirmation.

Every registration label must map explicitly to the persisted destination: the visible label, API key, and database column must be documented or mechanically aligned. Do not label `codigo_principal` as `CÓDIGO PROTHEUS`, and do not derive `codigo_protheus` from it. When both exist, expose separate fields such as `CÓDIGO` → `codigo_principal` and `CÓDIGO PROTHEUS` → `codigo_protheus` in create, read, edit, and detail views. Use the exact destination name in the UI when ambiguity could cause an operator to fill the wrong field.

### When to create vs. import

- Check `frontend/app/components/` for existing components before creating new ones
- If the component is used in 2+ pages, extract it to `frontend/app/components/`
- If page-specific, keep it local and note the pattern for future extraction

## Pattern: Reusable form grid

Forms follow a 2-column grid (`form-grid` class):
```tsx
<div className="form-grid">
  <label>Tipo *<input ... /></label>
  <label>Código *<input ... /></label>
  <label className="span-2">Observação<textarea rows={3} ... /></label>
</div>
```

Date inputs inside a `filter-panel` grid:
```tsx
<div className="filter-panel">
  <DateInputBR value={...} onChange={...} label="Data início" />
  <DateInputBR value={...} onChange={...} label="Data fim" />
  <button ...>Filtrar</button>
</div>
```

## Pattern: Export Dialog with column selection

When the user needs to export a list of rows to `.xlsx`, use a modal dialog with checkbox grid for column selection.

**Component**: `frontend/app/components/export-dialog.tsx`

**Props**: `onClose`, `origemAba?` (sheet filter), `modalidadePosse?` (ownership filter)

**Structure**:
```tsx
<dialog className="relation-dialog" open>
  <div className="relation-dialog-body export-dialog">
    <h3>Exportar Planilha</h3>
    <div className="export-column-actions">
      <button onClick={selectAll}>Selecionar todas</button>
      <button onClick={clearAll}>Limpar</button>
    </div>
    <div className="export-column-grid">
      {columns.map(col => (
        <label key={col.key}>
          <input type="checkbox" checked={selected.includes(col.key)} />
          <span>{col.label}</span>
        </label>
      ))}
    </div>
    <div className="relation-dialog-actions">
      <button onClick={onClose}>Cancelar</button>
      <button onClick={exportCustom}>Exportar Padrão</button>
    </div>
  </div>
</dialog>
```

**Download technique** — cria `<a>` efêmero, seta href na API, clica:
```tsx
const a = document.createElement('a');
a.href = '/api/v1/spreadsheets/export/ems';
a.download = '';
document.body.appendChild(a);
a.click();
document.body.removeChild(a);
```

**CSS** (`styles/tables.css`): `.export-dialog` (520px), `.export-column-grid` (auto-fill minmax 145px, max-height 300px), `.export-column-item`, `.export-column-actions`.

**Pitfalls**:
- **openpyxl gera .xlsx, não .xlsm**. Extensão `.xlsm` faz o Excel rejeitar com "formato inválido". Use media type `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet` e extensão `.xlsx`.
- Rota de exportação customizada deve ser `@router.get` (não POST) para funcionar com link `<a>` direto.
- Não use `wb.remove(wb.active)` — `active` pode ser `None`. Crie o workbook e use direto.

## Pattern: Full pagination (show all rows)

Quando o usuário pedir opção "Full" no seletor de linhas, use `0` como valor sentinela.

### Backend (FastAPI)
```python
limit: Annotated[int, Query(ge=0, le=100000)] = 0,
offset: Annotated[int, Query(ge=0)] = 0,
if limit == 0: limit = 100000
```

### Frontend
```tsx
const pageSizeOptions = [0, 50, 100, 200];       // 0 = Full
function normalizePageSize(raw) {                  // default = 0
  const v = Number(raw || 0);
  return pageSizeOptions.includes(v) ? v : 0;
}
params.set('limit', String(pageSize === 0 ? 100000 : pageSize));
if (pageSize !== 0) params.set('limit', String(pageSize));  // URL guard
```

### Paginação condicional
- `{pageSize > 0 && <span>Mostrando X–Y de Z</span>}`
- `{pageSize > 0 && <div className="pagination-row">...</div>}`
- `normalizeOffset`: `if (total <= 0 || pageSize <= 0) return 0`

## Related

See also: `maintenance-ui-cleanliness` for removing/replacing visible labels with sr-only patterns.
See also: `spreadsheet-backed-operational-bases` for backend openpyxl export patterns.