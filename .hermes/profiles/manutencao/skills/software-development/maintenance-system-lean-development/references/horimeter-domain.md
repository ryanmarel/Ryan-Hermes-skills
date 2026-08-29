# Horimeter / Abastecimento Domain

## Data source

Planilha ABAST exportada do Protheus, disponível em:
- Windows: `C:\Users\JM\OneDrive - Construtora Barbosa Mello SA\Área de Trabalho\Sis. Manutenção\ABAST-02.xlsx`
- Container: `/mnt/sis_manutencao/ABAST-02.xlsx`

## Excel structure

| Coluna | Índice (0-based) | Nome na planilha | Campo no sistema |
|---|---|---|---|
| D | 3 | Frota | `protheus` |
| L | 11 | Dt. Abastec. | `data_abastecimento` |
| M | 12 | Hora | `hora_abastecimento` |
| P | 15 | Quantidade | `quantidade_litros` |
| S | 18 | Contador 1 | `horimetro` |
| Y | 24 | O.S. Lubrif. | `os_lubrificacao` |

Row 1-2: header/empty. Row 3: column headers. Data starts at row 4.
~37k rows, 26 columns, sheet name "ABA".

## HorimeterRecord model

```python
class HorimeterRecord(Base):
    __tablename__ = 'horimetros'
    id: int (PK)
    equipamento_id: int | None (FK → equipamentos.id)
    protheus: str | None (indexed)
    data_abastecimento: str | None (indexed, formato YYYY-MM-DD)
    hora_abastecimento: str | None
    quantidade_litros: float | None (Numeric 12,3)
    horimetro: float | None (Numeric 18,3, indexed)
    os_lubrificacao: str | None
    arquivo_origem: str
    linha_origem: int
    created_at: datetime
```

## Import dedup key

Duplicate rows are identified by (protheus, data_abastecimento, horimetro) — same frota, same date, same meter reading → skip.

## Dashboard endpoints

| Endpoint | Descrição |
|---|---|
| `POST /api/v1/horimetros/importar` | Upload .xlsx (multipart), processa e armazena |
| `GET /api/v1/horimetros/dashboard?data_inicio=&data_fim=` | Cards com horas trabalhadas por equipamento |
| `GET /api/v1/horimetros/grafico?equipamento_ids=&data_inicio=&data_fim=&meta=` | Séries para gráfico comparativo |

## Hours calculation

See SKILL.md section "Horimeter hours calculation logic" for the full algorithm.

## Equipment matching

The `Frota` column from the spreadsheet is the PROTHEUS code. It matches to equipment via:

1. `_protheus_from_codigo(equipment.codigo_principal)` — the computed PROTHEUS value
2. `equipment.codigo_operacional` (uppercase)
3. `equipment.chave_ativo` (uppercase)

The lookup dictionary is built once per import call.