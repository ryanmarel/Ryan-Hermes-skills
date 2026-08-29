---
name: spreadsheet-backed-operational-bases
description: Build and validate operational web-app bases imported from Excel/CSV spreadsheets, preserving wide/unstable columns while adding filters, editing, tests, deployment safeguards, and documentation.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [spreadsheet, xlsx, csv, operational-dashboard, crud, validation, nextjs, fastapi]
---

# Spreadsheet-backed operational bases

## Quando usar

Use esta skill quando Ryan pedir para transformar uma planilha Excel/CSV em uma base/tela dentro do sistema operacional de manutenção/oficina, especialmente quando o pedido envolver:

- trazer os mesmos dados da planilha;
- preservar todas as colunas;
- criar tela parecida com Base Consilidada;
- adicionar pesquisa/filtros por coluna;
- adicionar opção de edição;
- importar dados para backend/banco;
- validar localmente e no servidor sem perder alterações manuais já feitas.

## Workflow recomendado

1. Localize e inspecione a planilha antes de modelar:
   - arquivo exato;
   - abas existentes;
   - linha do cabeçalho;
   - quantidade de registros;
   - nomes exatos das colunas;
   - colunas duplicadas.
2. Preserve todos os dados da planilha.
   - Para planilhas muito largas ou instáveis, evite criar 100+ colunas rígidas no banco.
   - Prefira uma tabela com metadados de origem e um campo JSON para os campos da planilha.
   - Para várias planilhas/abas diferentes no mesmo pedido, prefira uma base genérica única com `origem_planilha`, `origem_aba`, `linha_origem`, `cabecalhos` JSON e `dados` JSON.
   - Se Ryan pedir “todas separadas” ou demonstrar que o seletor único mistura demais, mantenha a base/API genérica, mas mude a UX: índice com cards por arquivo, links por aba e rota individual `/planilhas/[slug]` para cada fonte fixa.
   - Se `openpyxl`/`pandas` não estiver disponível ou for pesado demais, extraia `.xlsx` diretamente como ZIP/XML (`workbook.xml`, relationships, `sharedStrings.xml`, `sheetData`) em vez de desistir.
3. Renomeie cabeçalhos duplicados sem perder dado.
   - Exemplo: `Media Padrao`, `Media Padrao (2)`.
4. Para a UI, copie o padrão operacional já aceito pelo usuário:
   - filtros por coluna no cabeçalho da tabela;
   - filtros na URL;
   - contador de total, exibindo após filtros e filtros ativos;
   - botão limpar filtros;
   - tabela larga com rolagem;
   - ação clara por linha.
   - Para fontes separadas, crie uma página índice com cards e uma rota dinâmica por fonte; reutilize a mesma tabela em modo “fonte fixa” sem seletor e com banner da origem aberta.
5. Para edição:
   - exponha `PATCH /recurso/{id}` com payload parcial;
   - aceite somente colunas existentes;
   - rejeite coluna desconhecida com HTTP 400;
   - no frontend, envie apenas campos alterados;
   - destaque campos mais usados no começo do formulário, mas mantenha todos editáveis.
6. Em Next.js App Router:
   - se usar `useSearchParams`, envolva o componente cliente em `Suspense` na página para o build de produção não falhar.
7. Antes de deploy em ambiente com dados manuais:
   - gere backup do banco no servidor;
   - após deploy, valide que uma alteração manual conhecida continua salva.
8. Documente no Obsidian quando for parte do projeto de manutenção/oficina.

## Tela inicial sem importar dados

Quando Ryan pedir para criar a tela referente a uma planilha, mas disser para **não inserir/importar dados da planilha** e usar somente o que já existe no sistema:

1. Trate a planilha como referência visual/processual, não como fonte de carga.
2. Inspecione apenas cabeçalhos/abas para entender o modelo da tela, sem gerar seed, migration ou importação.
3. Reuse APIs atuais do sistema, normalmente equipamentos/base consolidada, para preencher apenas campos já existentes.
4. Mostre campos da planilha ainda sem fonte oficial como `Aguardando módulo`, `Sem dados` ou equivalente claro; não invente contagens, OS, peças, serviços ou status.
5. Não crie `POST`, `PATCH`, `DELETE`, endpoint novo ou tabela nova sem Ryan aprovar a modelagem.
6. Adicione navegação/entrada no dashboard/menu somente para a tela criada.
7. Valide explicitamente que a tela não escreve dados e que não consome endpoint fictício da nova base.
8. Se a tela usa Base Consolidada com campos calculados no schema, como `tag_operacional`, lembre que filtros SQL brutos não enxergam campos computados. Para busca por TAG operacional calculada, filtre após serializar/consolidar ou persista o campo antes de filtrar.

Exemplo de validação ad-hoc esperada para esse caso:

- arquivos da rota existem;
- frontend contém texto deixando claro `sem importação de planilha`;
- frontend usa somente API existente;
- frontend não contém `POST`/`PATCH`/`DELETE` nem endpoint fictício;
- menu/dashboard apontam para a rota;
- rota HTTP responde 200;
- busca por TAG operacional calculada retorna o equipamento esperado.

## Gates mínimos de validação

- Teste backend de listagem preservando total e colunas.
- Teste backend de filtro/detalhe.
- Teste backend de PATCH válido e PATCH inválido.
- Lint frontend sem erros.
- Build frontend com rota gerada.
- Suite geral do projeto verde.
- Para mudanças grandes de API/UI/dados, rode uma verificação ad-hoc determinística além da suíte: script temporário `/tmp/hermes-verify-*.py`, checando arquivos, CSV/volumes, respostas reais da API, PATCH válido/inválido e restauração de valor; reporte como ad-hoc e remova o script.
- Validação manual no navegador:
  - filtro por coluna aplicado pela URL;
  - contagem filtrada correta;
  - painel/formulário de edição abre;
  - edição salva;
  - valor de teste é restaurado;
  - console sem erro JavaScript.
- Se houver deploy:
  - backup criado;
  - containers healthy;
  - API responde no servidor;
  - edição via API no servidor muda/restaura um campo;
  - dados manuais anteriores preservados.

## Pitfalls

- Não substituir uma planilha larga por meia dúzia de campos “prováveis”. Leia a planilha e preserve todas as colunas.
- Não perder coluna duplicada: renomeie deterministicamente.
- Não editar dados reais em teste sem restaurar o valor original.
- Não fazer deploy depois de o usuário mexer manualmente no sistema sem backup prévio.
- Não encerrar só com build verde: para tela operacional, valide fluxo no navegador.

## Referências

- `references/editable-spreadsheet-backed-bases.md` — checklist detalhado extraído da criação da base de Horímetros com filtros por coluna, URL e edição JSON-backed.
- `references/generic-multi-workbook-bases.md` — padrão para consolidar muitas planilhas/abas em uma base genérica JSON-backed com seletor de fonte, filtros por coluna, edição segura e verificação ad-hoc.
- `references/separated-spreadsheet-pages.md` — padrão UX para transformar uma base genérica de várias planilhas em cards e rotas individuais por planilha/aba, sem duplicar backend.
