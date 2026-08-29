# DateInputBR — Componente de data DD/MM/AAAA com picker nativo

Arquivo: `frontend/app/components/date-input-br.tsx`
CSS: `frontend/styles/components.css`

## Comportamento

- Campo de texto aceita **só dígitos**, insere barra (`/`) automaticamente após o 2º e 4º dígito
- Máximo de 8 dígitos (DDMMAAAA)
- Ícone de calendário à direita abre o **picker nativo do navegador** (`<input type="date">` oculto)
- Valor externo sempre no formato **DD/MM/AAAA** — tanto `value` quanto `onChange`
- Prop `error` opcional: exibe borda vermelha + mensagem de erro abaixo do campo

## Funções utilitárias exportadas

| Função | Entrada | Saída | Descrição |
|--------|---------|-------|-----------|
| `brToIso(value)` | `12/03/1990` | `1990-03-12` | DD/MM/AAAA → ISO |
| `isoToBr(value)` | `1990-03-12` | `12/03/1990` | ISO → DD/MM/AAAA |
| `formatDateBr(value?)` | `1990-03-12` | `12/03/1990` | Formata qualquer data (ISO, Date, BR) |
| `isStartAfterEnd(startBR, endBR)` | `15/03/1990`, `10/03/1990` | `true` | Compara duas datas BR |

## Como usar

```tsx
import DateInputBR, { isStartAfterEnd, formatDateBr } from '@/app/components/date-input-br';

// Input com validação
<DateInputBR
  value={dataInicio}
  onChange={(v) => { setDataInicio(v); setDataError(''); }}
  label="Data início"
  error={dataError}
/>

// Display formatado
<span>{formatDateBr(item.data_importacao)}</span>

// Validação de período antes da chamada API
if (dataInicio && dataFim && isStartAfterEnd(dataInicio, dataFim)) {
  setDataError('Data início não pode ser maior que data fim.');
  return;
}
```

## Validação de período (data início <= data fim)

Implementar em toda tela que tiver par data início / data fim:

1. Criar estado `dataError` separado do `error` geral
2. No handler do botão de ação (Filtrar / Gerar gráfico), antes de chamar a API:
   ```tsx
   setDataError('');
   if (dataInicio && dataFim && isStartAfterEnd(dataInicio, dataFim)) {
     setDataError('Data início não pode ser maior que data fim.');
     return; // aborta a ação
   }
   ```
3. Passar `error={dataError}` nos dois `DateInputBR`
4. Limpar `dataError` ao digitar: `onChange={(v) => { setDataInicio(v); setDataError(''); }}`

## CSS classes

| Classe | Onde |
|--------|------|
| `.date-input-br-wrapper` | container externo |
| `.date-input-br-native` | `<input type="date">` oculto (sr-only) |
| `.date-input-br-field` | wrapper do texto + botão ícone |
| `.date-input-br-button` | botão calendário (ícone SVG) |
| `.date-input-br-error` | classe no `<input>` quando `error` está setado |
| `.date-input-br-msg` | div da mensagem de erro abaixo do campo |

## Telas que usam atualmente

- `frontend/app/equipamentos/horimetros/page.tsx` — Dashboard Horímetros (data início, data fim)
- `frontend/app/equipamentos/horimetros/grafico/page.tsx` — Gráfico de Horas Trabalhadas (data início, data fim)