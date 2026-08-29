# Atualização controlada por exportação Excel com marcações vermelhas

## Padrão validado

Quando uma exportação `.xls` do cadastro operacional retorna editada pelo usuário, a cor da fonte pode carregar instruções de remoção:

- linha inteira em vermelho: excluir o registro;
- coluna inteira em vermelho: retirar o campo da tela/exportação, não necessariamente apagar a coluna física do banco;
- células não vermelhas alteradas: atualizar os valores persistidos pelo ID estável ou chave operacional.

## Inspeção de `.xls` legado

Para arquivos OLE/BIFF (`Composite Document File V2`), `openpyxl` não serve. Use `xlrd` com formatação:

```python
book = xlrd.open_workbook(path, formatting_info=True)
cell = sheet.cell(row, col)
xf = book.xf_list[cell.xf_index]
font = book.font_list[xf.font_index]
rgb = book.colour_map.get(font.colour_index)
```

Considere vermelho real apenas com limiares conservadores, por exemplo R alto e G/B baixos. Classifique programaticamente:

```python
full_red_columns = [c for c in range(sheet.ncols) if all(is_red(sheet.cell(r, c)) for r in range(sheet.nrows))]
full_red_rows = [r for r in range(1, sheet.nrows) if all(is_red(sheet.cell(r, c)) for c in range(sheet.ncols))]
```

Sempre gere um relatório com endereço, cabeçalho, linha, ID, chave/TAG e RGB antes de escrever no banco.

## Regra de segurança para colunas

Não transforme automaticamente coluna vermelha em `NULL` no banco. Exportações frequentemente misturam:

- campos físicos;
- campos computados pelo read model;
- campos obrigatórios ou usados como identidade;
- metadados de qualidade e auditoria.

Se a marcação inclui Código atual, TAG, Tipo, status obrigatório ou campos calculados, apresente a lista e confirme se a intenção é:

1. retirar somente da UI/exportação;
2. limpar apenas campos físicos anuláveis;
3. alterar o schema.

A opção mais segura para colunas de apresentação é removê-las da UI/exportação e preservar os dados internos necessários.

## Persistência após reprocessamento

Excluir diretamente no PostgreSQL não basta quando a aplicação pode reprocessar uma planilha fonte. O próximo teste, restart ou endpoint de reprocessamento pode recriar o registro ou desfazer padronizações.

Depois da alteração:

1. execute o reprocessamento real;
2. confirme que registros excluídos não voltam;
3. codifique tombstones/allowlist de exclusão por chave operacional estável;
4. normalize correções de valor no importador, não apenas na tabela atual;
5. adicione teste que reprocessa e verifica exclusões e valores corrigidos;
6. valide novamente banco, API e comparação contra a exportação editada.

Para exclusão lógica, o importador pode atualizar campos cadastrais, mas nunca deve limpar `excluido_em`, `excluido_por_usuario_id` ou `exclusao_motivo`.

## Evidência mínima

- hash SHA256 da fonte imediatamente antes da aplicação;
- backup `pg_dump -Fc`, hash e `pg_restore --list`;
- contagens de linhas/colunas vermelhas;
- IDs/chaves removidos;
- quantidade por campo atualizado;
- comparação pós-operação com zero diferenças esperadas;
- teste de reprocessamento sem ressurreição;
- API retornando total final e ausência exata das chaves removidas;
- relatório Markdown ao lado da planilha.
