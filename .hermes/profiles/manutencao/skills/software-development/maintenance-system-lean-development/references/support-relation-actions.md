# Relação Apoio — ações e exportação

## Objetivo

A Relação Apoio é uma visão de registros mestre oriundos das bases `EQUIPTOS CBM` e `BASE ALUGADOS`. Não deve duplicar equipamentos em uma tabela própria.

## Inserir equipamento existente

Fluxo recomendado:

1. Menu `Ações` → `Inserir Equipamento`.
2. Buscar por código principal, código cliente ou CBM/GRM.
3. Backend valida que o equipamento pertence a uma das bases mestre.
4. Se já estiver marcado como `RELAÇÃO APOIO`, retornar 409.
5. Marcar o mestre com `origem_aba = 'RELAÇÃO APOIO'` e preservar a origem original em `origem_arquivos`.
6. Recarregar a listagem.

Não usar o formulário de cadastro manual para esse fluxo: inserir na relação significa vincular um registro já existente.

## Exportação nativa da aba

A exportação dedicada deve:

- ser uma rota GET;
- filtrar `origem_aba='RELAÇÃO APOIO'`;
- usar o título da aba `RELAÇÃO APOIO`;
- reproduzir os cabeçalhos reais da planilha;
- escrever o mesmo número de valores por linha que o número de cabeçalhos;
- usar `.xlsx` quando gerada por openpyxl.

A estrutura observada no workbook atual tem 31 colunas: dados cadastrais, mobilização, desmobilização, telemetria/documentos/observações e colunas finais vazias preservadas.

## Exportação genérica

O botão `Exportar` deve reutilizar o `ExportDialog` do EMS, passando:

```tsx
<ExportDialog origemAba="RELAÇÃO APOIO" ... />
```

Sem esse filtro, o diálogo exporta o mestre inteiro em vez da relação visível.

## Verificação mínima

```python
items = _fetch_all_equipment(db, origem_aba='RELAÇÃO APOIO')
assert len(_RELACAO_APOIO_HEADERS) == len(_relacao_apoio_cols(items[0]))
```

Também validar 409 para duplicação e 404 para código inexistente em teste de API.