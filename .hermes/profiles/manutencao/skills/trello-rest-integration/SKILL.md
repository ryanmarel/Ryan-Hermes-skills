---
name: trello-rest-integration
description: "Usar a API REST do Trello: cards e listas via curl."
version: 1.0.0
---

# Trello REST Integration

Como integrar o Hermes à API REST do Trello para ler/escrever por comando direto no chat (criar card, listar, mover, comentar, arquivar, reordenar colunas, aplicar etiqueta).

## Autenticação (API key + token)

- **API key**: https://trello.com/app-key (32 char hex)
- **Token** (escopo read,write,account): abrir no navegador logado
  `https://trello.com/1/authorize?expiration=never&scope=read,write,account&response_type=token&key=SUA_API_KEY`
  → retorna string `ATTA...`
- Guardar no `.env` do perfil/`HERMES_HOME` (fora do git, chmod 600): `TRELLO_API_KEY`, `TRELLO_TOKEN`, `TRELLO_DEFAULT_BOARD_ID`, `TRELLO_DEFAULT_BOARD_NAME`.
- **Validação rápida**: `GET https://api.trello.com/1/members/me` deve retornar nome/username (confirma login + escopos).
- Todos os endpoints usam `&key=$KEY&token=$TOK` em query params.

## Padrão de chamada

```bash
P=~/.hermes/profiles/<perfil>/.env
KEY=$(grep '^TRELLO_API_KEY=' "$P" | cut -d= -f2)
TOK=$(grep '^TRELLO_TOKEN=' "$P" | cut -d= -f2)
BOARD=$(grep '^TRELLO_DEFAULT_BOARD_ID=' "$P" | cut -d= -f2)
```

## Endpoints essenciais

| Ação | Método + rota | Params-chave |
|---|---|---|
| Quem sou eu | GET /1/members/me | fields |
| Meus quadros | GET /1/members/me/boards | fields=name,id,closed |
| Listas do quadro | GET /1/boards/$BOARD/lists | fields=name,id,closed,pos |
| Criar card | POST /1/cards | idList, name, desc (--data-urlencode desc para acentos) |
| Mover card | PUT /1/cards/$CARD_ID | idList |
| Comentar | POST /1/cards/$CARD_ID/actions/comments | text (--data-urlencode) |
| Cards de uma lista | GET /1/lists/$LIST_ID/cards | fields=name,id,desc,idList |
| Card individual | GET /1/cards/$CARD_ID | fields |
| Cards do quadro | GET /1/boards/$BOARD/cards | fields=name,id,idList,desc |
| Aplicar etiqueta | PUT /1/cards/$CARD_ID | idLabels (lista separada por vírgula) |
| Criar etiqueta | POST /1/boards/$BOARD/labels | name, color |
| Arquivar card | PUT /1/cards/$CARD_ID | closed=true |
| Arquivar lista | PUT /1/lists/$LIST_ID | closed=true |
| Reordenar coluna | PUT /1/lists/$LIST_ID | pos=N |

## Gotchas (pitfalls reais)

1. **Checklist**: criar checklist com `POST /1/checklists` retorna `invalid value for idCard`. O endpoint correto é **`POST /1/cards/$CARD_ID/checklists`** (name). Itens: `POST /1/checklists/$CHECKLIST_ID/checkItems` (name). Uma chamada errada pode deixar checklist duplicado vazio — verificar com `GET /1/cards/$CARD_ID/checklists` e remover vazios (`DELETE /1/checklists/$ID`).
2. **Reordenação de colunas**: os `pos` default do Trello são inteiros gigantes (~1.4e17). Para impor a ordem do fluxo, setar `pos` pequenos e sequenciais (1..N) via PUT /lists/{id}. Para conferir, ordenar listas por `pos`.
3. **Cor cinza não existe** no Trello. Alternativas: black, sky, pink, lime, orange.
4. **Nome → id de lista/etiqueta**: consultar `/lists` / `/labels` em tempo real e casar por `name` (strict match). Não confiar em ids da tabela (podem mudar se recriados).

## Segurança

- **Nunca** pipe saída untrusted do curl direto para `python3`/outro interpretador (execução sem inspeção). Para parsear JSON, salvar em arquivo e ler, ou validar a resposta antes.
- **Nunca exponha** `TRELLO_TOKEN`/`TRELLO_API_KEY` em texto — mascarar em logs/respostas.
- Coluna `Modulos` não é etapa de fluxo → vira etiqueta. Modelo recomendado: colunas = andamento; etiquetas = módulos. Card-modelo: título "<Módulo> — <tarefa>" MAIÚSCULAS, desc com STATUS, etiqueta do módulo, checklist de etapas.

## Validação pós-escrita

Após criar/mover/comentar, confirmar lendo o recurso de volta via GET (HTTP 200 não é garantia — dados podem estar errados). Reportar id/shortUrl.
