# ExcelFilterMenu — Filtro estilo Excel

## Arquivos
- `frontend/app/components/excel-filter-menu.tsx` — componente React
- CSS em `frontend/styles/tables.css` (classes `.excel-filter-menu-*`)

## Estrutura do menu

```
┌─ FILTRO CÓDIGO ────────────────────────┐
│                                         │
│  [A↓Z] Classificar de A a Z            │
│  [Z↓A] Classificar de Z a A            │
│ ─────────────────────────────────────── │
│  [X]  Limpar Filtro de "CÓDIGO"        │
│ ─────────────────────────────────────── │
│  [Pesquisar ______________]             │
│  ☑ (Selecionar Tudo)                    │
│  ☐ 3413058                              │
│  ☑ 3454057                              │
│  ... (scroll)                           │
│ ─────────────────────────────────────── │
│  3 de 10 itens selecionados   [OK] [Cancelar] │
└──────────────────────────────────────────┘
```

## Items removidos por Ryan

Ryan pediu explicitamente para remover:
- ~~Classificar por Cor~~
- ~~Modo de Exibição Planilha~~
- ~~Filtrar por Cor~~
- ~~Filtros de Texto~~

Apenas mantém: A-Z, Z-A, Limpar Filtro, input de busca, lista de checkboxes, OK/Cancelar.

## Comportamento

| Item | Ação |
|---|---|
| **A-Z / Z-A** | Aplica ordenação e FECHA o menu (não precisa de OK) |
| **Limpar Filtro** | Desabilitado se não há filtro ativo ou todos selecionados |
| **Campo "Pesquisar"** | Filtra lista de checkboxes em tempo real (client-side) |
| **Checkboxes** | Marca/desmarca individualmente; "Selecionar Tudo" com estado indeterminado se parcial |
| **OK** | Aplica filtros + ordenação pendente; fecha menu |
| **Cancelar / Escape / clique fora** | Descarta alterações; fecha menu |
| **Ícone funil (filter)** | Aparece azul no cabeçalho quando filtro ativo |

## Props

```typescript
type Props = {
  columnLabel: string;         // nome da coluna (ex: "CÓDIGO")
  allValues: string[];         // todos os valores disponíveis
  selectedValues: string[];    // valores atualmente selecionados
  activeFilter: boolean;        // se há filtro ativo na coluna
  sortDirection: '' | 'asc' | 'desc';
  searchQuery: string;         // texto de busca inicial (geralmente "")
  onSort: (dir: 'asc' | 'desc') => void;
  onFilterChange: (selected: string[]) => void;
  onClearFilter: () => void;
  onClose: () => void;
};
```

## Integração no cabeçalho da tabela

```tsx
<th>
  <div className="excel-filter-trigger">
    <span className={hasFilter ? 'excel-filter-active' : ''}>{column.label}</span>
    <button onClick={() => setOpen(open === column.key ? null : column.key)}>
      {hasFilter ? <FunilAzul /> : '⌄'}
    </button>
    {open === column.key && (
      <ExcelFilterMenu
        columnLabel={column.label}
        allValues={filterOptions}
        selectedValues={selected}
        activeFilter={hasFilter}
        sortDirection={sortBy === column.key ? sortDirection : ''}
        searchQuery=""
        onSort={(dir) => { setSortBy(...); setSortDirection(dir); setOpen(null); }}
        onFilterChange={(keep) => { setColumnFilter(column.key, keep.join('|')); }}
        onClearFilter={() => { setColumnFilter(column.key, ''); }}
        onClose={() => setOpen(null)}
      />
    )}
  </div>
</th>
```

## Pitfall: busca de filterOptions via API

A URL de busca pode ou não ter query string existente. Usar `&` cego quebra:

```typescript
// ERRADO: base sem ? vira url.com/path&busca=x
fetch(`${endpoint}&busca=${search}`)

// CERTO: detectar separador
const sep = endpoint.includes('?') ? '&' : '?';
fetch(`${endpoint}${sep}busca=${encodeURIComponent(search)}`)
```