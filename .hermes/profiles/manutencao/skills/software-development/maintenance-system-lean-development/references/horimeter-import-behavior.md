# Horimeter ABAST Import — Behavioral Rules

## Column layout (planilha ABAST)

| Coluna | Campo | Posição (0-indexed) |
|--------|-------|---------------------|
| D | Frota | 3 |
| L | Data abastecimento | 11 |
| M | Hora abastecimento | 12 |
| P | Quantidade (litros) | 15 |
| S | Horímetro | 18 |
| Y | OS lubrificação | 24 |

Dados começam na **linha 4** da planilha (cabeçalhos ocupam linhas 1-3).

## Regras de importação (refinadas nesta sessão)

### 1. Skip registros sem equipamento correspondente

```python
equip_id = lookup.get(frota.upper())
if equip_id is None:
    nao_encontrados += 1
    continue  # não adiciona ao banco
```

Antes: registros órfãos eram inseridos com `equipamento_id=NULL` e apareciam no dashboard sem dados.
Depois: são contados como `nao_encontrados` e ignorados.

### 2. `linha_origem` corrigido

```python
linha_origem=row_idx + 4,  # dados começam na linha 4 da planilha
```

Antes: `ignorados + len(records) + 1` produzia números absurdos (ex: 37.672).
Depois: reflete a linha real da planilha.

### 3. Limpeza de arquivo temporário

No router (`routers/horimeters.py`), após chamar `import_abast_spreadsheet()`:

```python
result = import_abast_spreadsheet(db, tmp_path)
try:
    os.remove(tmp_path)
except OSError:
    pass
return result
```

### 4. Unique constraint no banco

Migration `0017` — adiciona `uq_horimetros_protheus_data_horimetro` sobre `(protheus, data_abastecimento, horimetro)`.

Impede duplicatas quando a mesma planilha é importada duas vezes.

```sql
CREATE UNIQUE INDEX ON horimetros (protheus, data_abastecimento, horimetro);
```

Constraint já aplicada ao banco de produção. Antes de criar, executou `DELETE` de duplicatas existentes.

## Arquivos alterados

- `backend/app/services/horimeter_service.py` — `import_abast_spreadsheet()`: skip orphans, fix linha_origem
- `backend/app/routers/horimeters.py` — limpeza temp file
- `backend/migrations/versions/0017.py` — nova migration (unique constraint)