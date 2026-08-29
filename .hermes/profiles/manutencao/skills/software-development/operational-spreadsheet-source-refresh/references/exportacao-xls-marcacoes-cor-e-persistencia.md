# Revisão de banco por planilha exportada com marcações de cor

Use este padrão quando o usuário editar uma exportação do sistema e usar fonte vermelha para indicar linhas ou colunas que devem ser removidas.

## Leitura de `.xls` preservando formatação

Para arquivos BIFF `.xls`, use `xlrd` com `formatting_info=True`. A cor da fonte vem do XF da célula:

```python
book = xlrd.open_workbook(path, formatting_info=True)
cell = sheet.cell(row, col)
xf = book.xf_list[cell.xf_index]
font = book.font_list[xf.font_index]
rgb = book.colour_map.get(font.colour_index)
```

Não identifique vermelho apenas pelo índice de paleta. Resolva o RGB e use um critério explícito, por exemplo vermelho alto e verde/azul baixos. Gere:

- quantidade de células vermelhas;
- contagem por linha e coluna;
- colunas em que todas as células estão vermelhas;
- linhas de dados em que todas as células estão vermelhas;
- ID e chave operacional de cada linha marcada.

## Interpretação segura

Uma coluna visual vermelha não significa automaticamente `DROP COLUMN` ou `UPDATE ... SET campo = NULL`. Exportações misturam:

- campos físicos do banco;
- campos calculados do read model;
- identificadores obrigatórios;
- diferentes colunas visuais derivadas do mesmo campo físico.

Se uma marcação destruir TAG, Tipo, status `NOT NULL` ou campos calculados, apresente a colisão e peça uma decisão. Padrão seguro recomendado:

- linha inteira vermelha: excluir o registro, após checar vínculos;
- coluna inteira vermelha: ocultar da tela/exportação, preservando dados internos necessários;
- demais células alteradas: atualizar pelo ID estável ou chave operacional validada.

## Comparação planilha × API

1. Use a primeira linha como cabeçalho e o ID exportado como chave primária quando ele ainda existir.
2. Mapeie rótulos visuais para campos da API/read model e, separadamente, para campos físicos editáveis.
3. Normalize números inteiros do Excel (`4130001.0` → `4130001`), vazios, booleanos e listas antes da comparação.
4. Ignore colunas vermelhas ao calcular alterações de valor.
5. Separe diferenças acionáveis de diferenças calculadas/não persistíveis.
6. Salve plano JSON auditável antes de aplicar.

## Persistência após reprocessamento

A alteração direta no banco não está concluída se um importador da fonte primária puder recriar linhas excluídas ou sobrescrever valores corrigidos.

Após aplicar a transação:

1. Localize endpoints, testes e rotinas de reprocessamento.
2. Execute um reprocessamento real.
3. Verifique se exclusões e correções sobreviveram.
4. Se a fonte primária ainda contém dados antigos, implemente uma regra durável e testada:
   - tombstones/exclusões por chave operacional estável; e/ou
   - normalização de aliases durante o import.
5. Exponha contadores e lista das exclusões no resumo do import para auditoria.

Não use IDs de banco como tombstone quando um reprocessamento pode inserir o mesmo equipamento com outro ID. Use TAG/chave operacional normalizada.

## Testes que alteram dados compartilhados

Suites de integração podem chamar endpoints de reprocessamento e, portanto, modificar o mesmo banco de desenvolvimento usado pela aplicação. Por isso:

- faça backup antes;
- trate a suíte como potencialmente mutável;
- revalide total, chaves excluídas e valores corrigidos depois da suíte completa;
- mantenha os testes alinhados com o novo total operacional;
- evite buscas textuais vagas para provar exclusão (`q=Pendente` pode encontrar outro registro); compare chave/TAG exata nos itens retornados.

## Verificação mínima

- hash da planilha confirmado imediatamente antes da aplicação;
- backup com checksum e `pg_restore --list` válido;
- dependências/FKs dos registros a excluir verificadas;
- contagem da transação confere com o plano;
- comparação planilha × API retorna zero diferenças acionáveis;
- reprocessamento mantém exclusões e normalizações;
- testes backend, lint, build e QA do navegador passam;
- hash e contagens finais registrados em relatório ao lado da fonte.
