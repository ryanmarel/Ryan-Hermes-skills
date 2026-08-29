# Fleet Monitor — Monitoramento de Frota

Página em `/monitoramento` com grade de cards de equipamentos, ícones por tipo, último horímetro, tendência e barra de progresso.

## Arquivos

| Arquivo | Função |
|---|---|
| `frontend/app/monitoramento/page.tsx` | Página principal com grid, busca, loading |
| `frontend/app/components/fleet-monitor-card.tsx` | Card individual |
| `frontend/app/components/fleet-icons.tsx` | 10 SVGs de equipamentos |
| `frontend/app/lib/fleet-utils.ts` | Mapeamento tipo→ícone + tendência |
| `backend/app/routers/horimeters.py` | Rota `GET /horimetros/fleet-monitor` |
| `backend/app/services/horimeter_service.py` | `fleet_monitor_data()` |
| `frontend/app/globals.css` | Classes `.fleet-*` |

## Mapeamento de ícones

```typescript
function getIconByTipo(tipo: string | null): string {
  const t = (tipo || '').toUpperCase().trim();
  if (t.includes('ESCAVADEIRA') || t.includes('RETRO') || t.includes('LONGREACH') || t.includes('ANFIBIA'))
    return 'escavadeira';
  if (t.includes('CARREGADEIRA DE PNEUS')) return 'carregadeira_pneus';
  if (t.includes('CARREGADEIRA')) return 'carregadeira';
  if (t.includes('TRATOR DE ESTEIRAS')) return 'trator_esteira';
  if (t.includes('CAMINHÃO ARTICULADO') || t.includes('CAMINHAO ARTICULADO')) return 'caminhao_articulado';
  if (t.includes('CAMINHAO') || t.includes('CAMINHÃO')) return 'caminhao';
  if (t.includes('BRITADOR') || t.includes('ALIMENTADOR') || t.includes('PENEIRA')) return 'britador';
  if (t.includes('GUINDASTE') || t.includes('GUINCHO') || t.includes('GUINDAUTO')) return 'guindaste';
  if (t.includes('CARRETA') || t.includes('CARGA SECA') || t.includes('BAU')) return 'carreta';
  if (t.includes('AUTOMOVEL') || t.includes('VEICULO LEVE')) return 'veiculo_leve';
  return 'generico';
}
```

## Tendência

| Comparação | Tendência | Seta | Cor |
|---|---|---|---|
| último > penúltimo | `up` | ↑ | verde |
| último < penúltimo | `down` | ↓ | vermelho |
| igual ou sem dados | `neutral` | — | cinza |

O último e penúltimo horímetro são as leituras mais recentes do equipamento, ORDER BY data/hora/horimetro.

## Dados da API

`GET /api/v1/horimetros/fleet-monitor` → `FleetItem[]`

```typescript
type FleetItem = {
  id: number;
  codigo: string;
  tipo: string | null;
  descricao: string | null;
  ultimo_horimetro: number | null;
  horas_trabalhadas: number | null;  // (reservado)
  tendencia: 'up' | 'neutral' | 'down';
  porcentagem: number;  // 0-100 baseado em média diária
};
```

## Porcentagem (barra de progresso)

Calculada como `min(100, (media_diaria / 10) * 100)` onde `media_diaria = (último_horimetro - primeiro_horimetro) / dias`. Meta de ~10h/dia = 100%.

Protegido com try/except contra `data_abastecimento = None`, horímetro = None, ou datas inválidas.

## Layout

- Grid CSS `repeat(auto-fill, minmax(230px, 1fr))` — ~5 colunas em desktop, ajusta com zoom
- Cada card: ícone 44px + código 16px bold + tipo em caixa alta → divider → 2 colunas de métricas → barra de progresso
- Barra de busca no topo filtra por código, tipo ou descrição

## Pitfalls

- `strptime()` pode receber `None` em data se o registro não tiver `data_abastecimento`. Sempre verificar antes de chamar.
- O `fleet_monitor_data()` faz SELECT full scan na tabela horimetros. Com 32K registros é rápido; com centenas de milhares pode precisar de índice.
- Ícones são SVGs inline em arquivo separado (~6KB). Não é necessário carregar biblioteca de ícones. Adicionar novos ícones = adicionar o SVG + mapear no `getIconByTipo` + importar no `FleetIcon` switch.