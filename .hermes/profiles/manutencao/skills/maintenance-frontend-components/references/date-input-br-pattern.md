# DateInputBR — padrão de input de data BR com picker nativo

## Component Path

`frontend/app/components/date-input-br.tsx`

## CSS Path

`frontend/styles/components.css`

## Implementation Summary

The component wraps a visible `<input type="text">` (DD/MM/AAAA) with a hidden `<input type="date">` triggered by a calendar-icon button.

### State flow

```
Parent state (DD/MM/AAAA)
  ├──→ text field shows directly
  └──→ on button click: brToIso() → hidden picker → showPicker()
       → on picker change: isoToBr() → onChange(DD/MM/AAAA)
```

### Key implementation details

1. **Hidden input uses `key` for reactivity** — the `<input type="date">` has `key={isoValue || 'empty'}` so React remounts it when the external value changes, keeping `defaultValue` in sync.

2. **Text filter** — `onChange` on the text field runs `.replace(/[^\d/]/g, '')` to block non-digit/non-slash characters.

3. **Picker button** — calls `showPicker()` on the hidden input. Falls back to `focus() + click()` on browsers that don't support `showPicker()`.

4. **Accessibility** — the hidden input has `aria-hidden="true"` and `tabIndex={-1}`; the text field has `aria-label={label}`.

### Complete component source

```tsx
'use client';

import { useRef } from 'react';

export function brToIso(value: string): string {
  const m = value.match(/^(\d{2})\/(\d{2})\/(\d{4})$/);
  if (m) return `${m[3]}-${m[2]}-${m[1]}`;
  return '';
}

export function isoToBr(value: string): string {
  const m = value.match(/^(\d{4})-(\d{2})-(\d{2})$/);
  if (m) return `${m[3]}/${m[2]}/${m[1]}`;
  return '';
}

export function formatDateBr(value?: string | null): string {
  if (!value) return '-';
  let br = isoToBr(value);
  if (br) return br;
  br = brToIso(value);
  if (br) return value; // já veio em DD/MM/AAAA
  const date = new Date(value);
  if (!Number.isNaN(date.getTime())) {
    return date.toLocaleDateString('pt-BR');
  }
  return '-';
}

type DateInputBRProps = {
  value: string;
  onChange: (value: string) => void;
  label: string;
  placeholder?: string;
};

export default function DateInputBR({
  value, onChange, label, placeholder = 'dd/mm/aaaa',
}: DateInputBRProps) {
  const dateInputRef = useRef<HTMLInputElement>(null);

  function handlePickerChange(e: React.ChangeEvent<HTMLInputElement>) {
    const iso = e.target.value;
    onChange(iso ? isoToBr(iso) : '');
  }

  function handleTextChange(e: React.ChangeEvent<HTMLInputElement>) {
    const filtered = e.target.value.replace(/[^\d/]/g, '');
    onChange(filtered);
  }

  function openPicker() {
    const iso = brToIso(value);
    if (dateInputRef.current) {
      const nativeInput = dateInputRef.current;
      if (iso) nativeInput.value = iso;
      try { nativeInput.showPicker?.(); }
      catch { nativeInput.focus(); nativeInput.click(); }
    }
  }

  const isoValue = brToIso(value);

  return (
    <div className="date-input-br-wrapper">
      <input
        ref={dateInputRef}
        type="date"
        defaultValue={isoValue || ''}
        key={isoValue || 'empty'}
        onChange={handlePickerChange}
        className="date-input-br-native"
        aria-hidden="true"
        tabIndex={-1}
      />
      <div className="date-input-br-field">
        <input
          type="text"
          value={value}
          onChange={handleTextChange}
          placeholder={placeholder}
          aria-label={label}
          autoComplete="off"
        />
        <button
          type="button"
          className="date-input-br-button"
          onClick={openPicker}
          aria-label="Abrir calendário"
          title="Selecionar data"
          tabIndex={-1}
        >
          <svg width="18" height="18" viewBox="0 0 24 24"
            fill="none" stroke="currentColor" strokeWidth="2"
            strokeLinecap="round" strokeLinejoin="round">
            <rect x="3" y="4" width="18" height="18" rx="2" ry="2" />
            <line x1="16" y1="2" x2="16" y2="6" />
            <line x1="8" y1="2" x2="8" y2="6" />
            <line x1="3" y1="10" x2="21" y2="10" />
          </svg>
        </button>
      </div>
    </div>
  );
}
```

## Pages using DateInputBR

- `frontend/app/equipamentos/horimetros/page.tsx` — filtro Data início / Data fim
- `frontend/app/equipamentos/horimetros/grafico/page.tsx` — filtro Data início / Data fim

## When to replicate this pattern

Any screen that needs:
- A date input in DD/MM/AAAA format
- Both manual typing AND a native calendar picker
- Consistent BR locale throughout the system
