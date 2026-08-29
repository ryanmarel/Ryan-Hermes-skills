# CSV-like Excel import (single-column with comma-separated values)

## Context

Some ABAST/abastecimento spreadsheets from the ERP export as a single column (column A) where each cell contains all fields separated by commas — effectively a CSV pasted into Excel. The `openpyxl` parser returns `len(row) == 1` for each row.

## Detection heuristic

The `_get_rows()` function in `horimeter_service.py` detects this automatically:

```python
raw = list(ws.iter_rows(min_row=4, values_only=True))
if raw and len(raw[0]) == 1 and isinstance(raw[0][0], str) and ',' in raw[0][0]:
    return [tuple(_parse_csv_row(row[0])) for row in raw]
```

Conditions:
- Only 1 column in the result
- Value is a string containing commas
- Parses with Python's `csv.reader` (handles quoted fields correctly)

## Real example: scqlq240.xlsx

This file was exported from an ERP system with this structure:

- **Aba:** `scqlq240`
- **Linhas:** 271 (rows 1-3 header, rows 4-271 data)
- **Colunas:** 1 (all data in column A, comma-separated)
- **Cabeçalho (linha 3):** `Filial,"N. Abastec.","Placa","Frota","Descricao","Cod. Posto","Loja","Descricao","CNPJ/CPF","Combustivel","N. Nota/Req","Dt. Abastec.","Hora","Tanque","Bomba","Quantidade","Vlr.Unitario","Valor Total","Contador 1","Contador 2","Cod. Viagem","Escala","Motorista","Nome","O.S. Lubrif.","ID Abas. CTA"`
- **Dados:** linha 4 em diante, ex: `010148,"000000000038007","","3454057","ESCAVADEIRA HIDRAULICA 349DL","024200","73","BSS","17.185.786/0049-06","002","","19/08/2026","14:04","05","05","0,01","6,25","0,063","12508","0","","","001","PADRAO","015340","0",`

## Column mapping (0-indexed after parsing)

| Index | Content | Maps to |
|-------|---------|---------|
| 3 | Frota | `protheus` / lookup key |
| 11 | Data | `data_abastecimento` |
| 12 | Hora | `hora_abastecimento` |
| 15 | Quantidade (L) | `quantidade_litros` |
| 18 | Contador 1 (horímetro) | `horimetro` |
| 24 | OS Lubrificação | `os_lubrificacao` |

## Result

Successfully imported 240 records from `scqlq240.xlsx` with 4 unknown frotas (equipment not in database).