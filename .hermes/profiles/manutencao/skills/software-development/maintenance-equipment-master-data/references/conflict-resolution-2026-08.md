# Sessão de resolução de conflitos — Agosto 2026

Resolução real de conflitos de importação nas 3 abas (EQUIPTOS CBM, RELAÇÃO EMS, BASE ALUGADOS).

## Conflitos encontrados

| Equipamento | Tipo | Motivo | Solução |
|---|---|---|---|
| ID 119 (TE-0125) = 3512125 | CONFLITO oficial | `codigo_principal=3512125` idêntico ao equipamento real ID 124 (3512125). Não é um equipamento válido. | Excluir ID 119 (horímetros órfãos também excluídos: 339 registros) |
| DES02 (placa TDW0A05) = CBM-023 (idem) | CONFLITO indício | Mesma placa na BASE ALUGADOS e na RELAÇÃO EMS — mesmo veículo, cadastro duplicado | Excluir DES02 (mantida em CBM-023) |
| DES03 (placa TDV5D10) = CBM-024 (idem) | CONFLITO indício | Mesmo veículo, cadastro duplicado | Excluir DES03 |
| DES09 (placa TEH0B31) = CBM-030 (idem) | CONFLITO indício | Mesmo veículo, cadastro duplicado | Excluir DES09 |
| TI-030 = TI-010 (placa 5550) | CONFLITO indício | Mesmo veículo, cadastro duplicado | Excluir TI-030 |
| TI-031 = TI-013 (placa 5604) | CONFLITO indício | Mesmo veículo, cadastro duplicado | Excluir TI-031 |
| 4130001, 4130002 (placa='0') | CONFLITO indício | Placa='0' tratada como valor válido pelo sistema antes da correção | Setar placa='0' para NULL no BD + corrigir código para tratar '0' como vazio |
| SWITCH+PTMP (MAC duplicado) | Duplicata cadastral | Mesmo MAC em 2 registros de alugados | Excluir duplicatas |

## Correções no código necessárias

1. `BLANK_VALUES` deve incluir `'0'`
2. `_clean()` deve retornar `None` para `'0'`
3. `_field_value()` deve retornar `None` para `cleaned == '0'`
4. `_normalized_identifier()` deve ignorar `'0'`
5. `placa = '0'` e `serie = '0'` no banco devem ser `UPDATE SET NULL` antes de reimportar

## Ordem para resolução de conflitos

1. Executar preview da aba com mais conflitos (BASE ALUGADOS)
2. Para cada CONFLITO/POSSIVEL_DUPLICADO:
   a. Identificar equipamentos envolvidos via SQL
   b. Verificar se é mesmo veículo (placa e/ou série)
   c. Se for duplicata: excluir o registro de menor qualidade
   d. Se for fantasma: excluir direto
3. Limpar `placa='0'` e `serie='0'` para NULL
4. Re-preview
5. Confirmar importação

## Resultado final

Após resolução:
- 983 equipamentos (sem duplicatas de placa)
- 32.690 horímetros válidos (zero órfãos)
- EQUIPTOS CBM: 708 sem alteração, 2 conflitos (4130001/4130002 — ignorados)
- RELAÇÃO EMS: 247 sem alteração, 2 conflitos (idem)
- BASE ALUGADOS: 267 sem alteração, 13 conflitos (esperados — placas que batem com CBM)