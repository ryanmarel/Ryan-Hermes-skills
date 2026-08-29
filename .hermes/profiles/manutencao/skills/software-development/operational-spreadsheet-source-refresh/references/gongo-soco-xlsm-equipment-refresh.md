# Relação Gongo Soco `.xlsm` — sincronização de equipamentos

Use este padrão quando a base oficial for uma planilha Excel macro-enabled (`.xlsm`) viva em OneDrive/SharePoint/Windows e o sistema precisar sincronizar cadastro de equipamentos.

## Fonte e abas

Fonte validada nesta sessão:

```text
C:\Users\JM\Construtora Barbosa Mello SA\Arquivos Obra 148 - 2 - CONTROLE DE MANUTENÇÃO\02 - HISTOGRAMAS EQUIPAMENTOS\Relação de equipamentos Filial 010148  Obra BSS GONGO SOCO.xlsm
```

Abas operacionais usadas:

- `RELAÇÃO EMS`
- `RELAÇÃO APOIO`
- `BASE ALUGADOS`
- `EQUIPTOS CBM`

Abas resumo/capa/histograma não devem virar registros operacionais.

## Leitura segura sem depender de openpyxl

Para `.xlsm`, pode ler direto como ZIP/XML usando:

- `xl/workbook.xml`
- `xl/_rels/workbook.xml.rels`
- `xl/sharedStrings.xml`
- `xl/worksheets/sheet*.xml`

Isso evita regravar a planilha e preserva macros/estrutura. Para extrair valor de célula:

1. converter referência `A1`/`AB8` para índice de coluna;
2. se `cell.attrib['t'] == 's'`, buscar em `sharedStrings`;
3. normalizar headers removendo quebras de linha e espaços repetidos;
4. converter serial Excel de datas (`30000..60000`) para `dd/mm/yyyy` nos campos de data/vencimento.

## Headers por tipo de aba

- `RELAÇÃO EMS` e `RELAÇÃO APOIO`: cabeçalho na linha 8.
- `BASE ALUGADOS` e `EQUIPTOS CBM`: cabeçalho na linha 3.

Mapeamentos úteis:

- `C.B.M` → `CÓDIGO`
- `DESCRICAO TIPO` → `TIPO`
- `DESCRIÇÃO CARACTERÍSTICA` → `DESCRIÇÃO`
- `CAP.` → `CAPAC.`
- `OBRA \nORIGEM` / `OBRA  ORIGEM` → `OBRA ORIGEM`
- `HORÍMETRO DIARIO ` → `HORÍMETRO DIARIO DESMOB`
- `HORÍMETRO ACUMULADO ` → `HORÍMETRO ACUMULADO DESMOB`
- `HIGIENIZAÇÃO TANQUE - AGUA POTÁVEL` → `HIGIENIZAÇÃO TANQUE AGUA POTÁVEL`
- `OBSERVAÇÕES - GESTÃO DE DOCUMENTOS` / `OBSERVAÇÃO` → `OBSERVAÇÕES`

## Modelo de dados recomendado

Além dos campos principais de `equipamentos`, armazenar grupos JSON para manter fidelidade da planilha:

- `cadastro_dados`
- `mobilizacao_dados`
- `desmobilizacao_dados`
- `gestao_documentos_dados`

Também são úteis:

- `capacidade`
- `fonte_cadastro`
- `origem_aba`

Na UI de detalhe, mostrar esses grupos como seções separadas dentro de Gestão Equipamentos.

## Sincronização/upsert

- Criar backup antes de alterar o banco.
- Calcular SHA256 da planilha imediatamente antes da importação e registrar no histórico.
- Usar chave cadastral oficial, nesta ordem: `chave_ativo`, `codigo_principal`, `codigo_cliente`, `tag`.
- Evitar usar `série` como chave de upsert principal: série pode repetir ou gerar sobrescrita indevida entre bases.
- Atualizar registros existentes e inserir novos.
- Não remover automaticamente equipamentos ausentes da planilha sem decisão explícita do usuário.
- Depois de inserir/atualizar um registro, atualizar o índice em memória usado pelo upsert, para evitar duplicidade no mesmo lote.

## Verificação mínima

- Conferir resumo da importação: linhas brutas, equipamentos únicos, duplicidades mescladas, inseridos/atualizados/removidos, SHA256.
- Conferir contagem no banco por `origem_aba`.
- Buscar exemplos de cada tipo de aba via API.
- Verificar a tela Gestão Equipamentos com botão de sincronização.
- Verificar detalhe de um equipamento real com os quatro grupos visíveis.

## Pitfalls

- IDs de migração Alembic precisam caber no tamanho da coluna `alembic_version.version_num` do projeto; use IDs curtos, por exemplo `0014_equip_grupos`, não nomes longos.
- `JSON default=dict` no SQLAlchemy não preenche registros antigos; schemas Pydantic devem aceitar `None` ou a migração deve backfillar `{}`.
- Testes antigos podem codificar contagens da base anterior; ao trocar a fonte oficial, atualizar os testes do contrato da nova fonte e separar falhas esperadas por fixtures legadas.
