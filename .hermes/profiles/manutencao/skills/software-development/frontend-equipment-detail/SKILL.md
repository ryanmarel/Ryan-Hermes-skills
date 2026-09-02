---
name: frontend-equipment-detail
description: Handle equipment detail for Manutenção Oficina frontend.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [frontend, react, typescript, equipment-detail, nextjs]
---

# Frontend Equipment Detail

## When to use

Use when implementing or modifying the equipment detail view/edit functionality in the Manutenção Oficina system, particularly when working with Next.js, React, and TypeScript.

## Common Patterns

### Equipment Detail View Structure

The equipment detail view typically contains:
- Tabbed interface for different sections (Dados, Mobilização, Desmobilização, Documentos, etc.)
- View mode showing equipment data in a read-only format
- Edit mode allowing modification of equipment data
- Success/error messaging with appropriate timeouts

### Canonical equipment data fallback

Manual registration may persist identification fields in canonical equipment columns while imported records also carry spreadsheet JSON groups. The `Dados Equipamento` tab must not read only `cadastro_dados`: compose its view/edit input from canonical columns (`codigo_principal`, `codigo_protheus`, `codigo_cliente`, `tipo`, `marca`, `modelo`, `placa`, `serie`, `ano`, `capacidade`, `situacao`, `empresa`) plus JSON extensions. Keep `CÓDIGO` and `CÓDIGO PROTHEUS` as distinct fields; `protheus` must not be derived from `codigo_principal`. Define precedence explicitly and test a manually created record with empty `cadastro_dados`.


2. System switches to edit mode for that section
3. Form fields are populated with current equipment data
4. User makes changes and clicks "Salvar alterações"
5. System validates and saves changes via API
6. Success message is displayed for 10 seconds then automatically hidden
7. System returns to view mode

### Field Rendering

Fields are typically rendered using a mapping approach:
```tsx
{[
  ['fieldKey', 'LABEL', 'inputType'],
  // ... more fields
]}.map(([field, label, kind]) => (
  <label key={field} className={kind === 'textarea' ? 'span-2' : ''}>
    {label}
    {renderField(field, kind)}
  </label>
))
```

Where `renderField` handles different input types (input, select, textarea).

## Pitfalls & Solutions

### JSX Syntax Errors
**Problem**: Unexpected token errors when using JSX, often due to misplaced braces or parentheses.
**Solution**: 
- Ensure proper JSX element closing: `<input />` not `<input> }`
- Check array.map() syntax: `{items}.map(...)` not `{items]}.map(...)`
- Verify conditional rendering syntax: `{condition && <Component />}`  
- Use proper parentheses grouping in JSX expressions

### Array.map() Syntax Issues
**Problem**: Errors like "Unexpected token. Did you mean '{'>'}' or '>'?"
**Solution**: 
- Remove extra closing braces before `.map()`: change `] }` to `]`
- Ensure proper grouping: `{ [items] }.map(...)` not `{ [items] }.map(...)`
- Check for escaped newlines in template literals that break JSX parsing

### Unclosed JSX Expression Braces
**Problem**: "Unterminated regexp literal" at `</div>` or similar closing tags. The JSX parser sees the `/` in `</div>` as starting a regex because it's still inside an unclosed JSX expression.

**Root cause**: A JSX expression block `{([...]).map(...)}` is missing the final `}`. The pattern `{([...array]).map(...)}` opens with `{`, then `(`, then `[` — each must be matched on the way out:
```
{      ← opens JSX expression
 (     ← wraps the array literal
  [...] ← the array
 ).map(...) ← close paren, call .map
 }    ← closes JSX expression — MISSING if you only write `))`
```

**Example** (broken → fixed):
```tsx
{([
  ['field1', 'LABEL', 'input'],
]).map(([field, label, kind]) => (
  <label key={field}>{label}</label>
))}    ← needs the } to close the JSX expression
```

**Check**: If you see `))` alone on a line right before `</div>` or another JSX element, compare with the opening `{([` — you likely need `))}` not `))`.

### State Management for Editing
**Problem**: Edit forms not properly initializing with current data or not resetting after save/cancel.
**Solution**:
- Initialize edit form values when entering edit mode: `setEditForm(buildEditForm(currentData))`
- Reset edit form when exiting edit mode: `setEditForm({})` or call reset function
- Clear editing state after successful save: `setEditingSection(null)`
- Use proper cleanup in useEffect dependencies

### Success Message Timeout
**Problem**: Success messages not disappearing automatically or disappearing too quickly.
**Solution**:
- Use `setTimeout(() => setShowSuccess(false), 10000)` for 10-second timeout
- Clear the timeout if component unmounts or state changes unexpectedly
- Consider using useTimeout hook for cleaner cleanup

### Field Duplication
**Problem**: Same field appearing multiple times in view or edit forms.
**Solution**:
- Check field definition arrays for duplicate entries
- Ensure removal of unwanted fields (like MOBILIZAÇÃO, DESMOBILIZAÇÃO, Campos complementares) from display field arrays
- Verify that data objects passed to components don't contain duplicate keys

## Validation Checklist

Before considering work complete:
- [ ] Run `npm run lint` and fix any errors
- [ ] Run `npm run build` to ensure no TypeScript errors
- [ ] Test the specific equipment detail view in both view and edit modes
- [ ] Verify that edit mode shows only the intended fields
- [ ] Confirm that saving works and shows success message for ~10 seconds
- [ ] Check that cancel button properly returns to view mode
- [ ] Ensure no console errors in browser dev tools
- [ ] Validate that unwanted sections (Mobilização, Desmobilização, etc.) don't show edit buttons
- [ ] Test that editing one section doesn't affect others

## Example Implementation

For the equipment detail view, when implementing edit functionality:

```tsx
// State
const [editingSection, setEditingSection] = useState<null | TabKey>(null);
const [editForm, setEditForm] = useState<EditForm>({});
const [showSuccess, setShowSuccess] = useState(false);

// View mode rendering
{editingSection === 'dados' ? (
  // Edit form for dados section
  <section className="card chart-card edit-section-card">
    <h3>CADASTRO EQUIPAMENTO</h3>
    <div className="form-grid">
      {cadastroDisplayFields.map(([field, label, kind]) => (
        // Field rendering logic
      ))}
    </div>
  </section>
) : (
  // View mode for dados section
  <OrderedGroupSection 
    title="DADOS EQUIPAMENTO" 
    data={viewData} 
    fields={cadastroDisplayFields} 
  />
)}

// Edit button
<button 
  className="secondary-button" 
  type="button" 
  onClick={() => setEditingSection('dados')}
>
  Editar Dados Equipamento
</button>

// Save handler
const saveEquipment = async () => {
  setSaving(true);
  try {
    // API call to save
    await api.updateEquipment(id, editForm);
    setShowSuccess(true);
    setEditingSection(null); // Return to view mode
    // Auto-hide success message after 10 seconds
    setTimeout(() => setShowSuccess(false), 10000);
  } catch (error) {
    // Handle error
  } finally {
    setSaving(false);
  }
};

// Success message
{showSuccess && (
  <div className="success-message">
    Equipamento atualizado com sucesso.
  </div>
)}
```

## Related Skills

- maintenance-system-lean-development: Overall approach for Manutenção Oficina system development
- react-patterns: React component patterns and best practices
- frontend-patterns: Frontend development patterns for React/Next.js