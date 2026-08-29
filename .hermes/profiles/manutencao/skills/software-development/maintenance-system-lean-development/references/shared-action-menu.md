# Shared action menu for equipment list screens

Use this pattern when operational list screens repeat import/export/source actions.

## Structure

- Keep the existing shared `ActionMenu` component in `frontend/app/components/action-menu.tsx`.
- The list component builds variant-specific items in one action factory.
- Render one compact trigger in the filter/action row:

```tsx
<ActionMenu actions={getActionMenuItems()} triggerLabel="Ações" />
```

- Keep the file input hidden in the page and give it a stable id:

```tsx
<input id="equipment-upload" ref={uploadRef} className="sr-only" type="file" />
```

- The menu callback opens it at click time:

```tsx
onClick: () => {
  document.getElementById('equipment-upload')?.click();
}
```

## Why the callback shape matters

React Compiler's `react-hooks/refs` rule may flag a render-time call chain when the action factory closes over a helper that reads `uploadRef.current`. Do not read `ref.current` while constructing the rendered action array. Resolve the target only inside the user event callback.

## Test shape

Open the trigger before asserting menu entries:

```ts
await page.getByRole('button', { name: 'Ações' }).click();
await expect(page.getByRole('menuitem', { name: 'Importar planilha' })).toBeVisible();
```

Keep variant-specific labels explicit: CBM may expose `Exportar CBM`; the rented-base screen may expose `Exportar Alugados`; both can expose `Exportar Padrão` where supported.
