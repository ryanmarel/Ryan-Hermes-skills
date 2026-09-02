---
name: trello-manutencao
description: "Acessar o Trello: criar card, listar, mover, comentar."
version: 1.0.0
---

# Trello Manutenção Oficina

Integração do Hermes com o quadro **"Sistema Gestão Manutenção"** (Trello) via API REST, para ler/escrever por comando direto no chat.

## Credenciais

Definidas no `.env` do perfil (`/home/jm/.hermes/profiles/manutencao/.env`). NUNCA exponha os valores nas respostas.

- `TRELLO_API_KEY` — API key do Trello (conta ryanmarceldeassuncao1)
- `TRELLO_TOKEN` — token com escopo `read,write,account`
- `TRELLO_DEFAULT_BOARD_ID` — `6a97563276ca1fcc14b19df0` (quadro Sistema Gestão Manutenção)
- `TRELLO_DEFAULT_BOARD_NAME` — `Sistema Gestão Manutenção`

## Contexto do quadro (referência)

Quadro-alvo: **Sistema Gestão Manutenção** (id `6a97563276ca1fcc14b19df0`).

**Modelo: colunas = andamento; etiquetas = módulos.**

Listas (fluxo, em ordem):

| Lista | id |
|---|---|
| Ideias e melhorias | `6a9757181de679e37730fe92` |
| Aguardando análise | `6a976517cf68c3def5aa208d` |
| A fazer | `6a97563276ca1fcc14b19df6` |
| Em desenvolvimento | `6a97563276ca1fcc14b19df7` |
| Aguardando minha validação | `6a976517d9a726e0a6ee3b28` |
| Correções necessárias | `6a976517e2ab04865a3fdc48` |
| Concluído | `6a97563276ca1fcc14b19df8` |

Etiquetas (módulos): azul=GESTAO DE EQUIPAMENTOS (`6a97563276ca1fcc14b19e01`), roxo=HORIMETROS (`6a97563276ca1fcc14b19e00`), amarelo=BACKLOG (`6a97563276ca1fcc14b19dfd`), verde=DASHBOARD (`6a97563276ca1fcc14b19dfc`), vermelho=CORRECAO URGENTE (`6a97563276ca1fcc14b19dff`), preto=ESTRUTURA GERAL (`6a976515a13752c68ca90b5e`), laranja=livre (`6a97563276ca1fcc14b19dfe`).

Cards de módulo viraram etiquetas (coluna "Modulos" arquivada). Card-modelo do Ryan: título "<Módulo> — <tarefa>" em MAIÚSCULAS, descrição com STATUS + objetivos, etiqueta do módulo e checklist de etapas.

> Os IDs de listas/labels podem mudar se forem recriados manualmente. sempre que o usuário falar "listar listas/etiquetas", consulte a API em tempo real (endpoint `/lists` e `/labels`) em vez de confiar na tabela. Usar a tabela acima só como fallback rápido.

## Comandos (via chat)

Sempre carregar env do .env do perfil antes de calcular credenciais:
```bash
P=/home/jm/.hermes/profiles/manutencao/.env
KEY=$(grep '^TRELLO_API_KEY=' "$P" | cut -d= -f2)
TOK=$(grep '^TRELLO_TOKEN=' "$P" | cut -d= -f2)
BOARD=$(grep '^TRELLO_DEFAULT_BOARD_ID=' "$P" | cut -d= -f2)
```

### Listar quadros
```bash
curl -s "https://api.trello.com/1/members/me/boards?key=$KEY&token=$TOK&fields=name,id,closed"
```

### Listar listas de um quadro
```bash
curl -s "https://api.trello.com/1/boards/$BOARD/lists?key=$KEY&token=$TOK&fields=name,id,closed"
```

### Criar card
```bash
# LIST_ID: id da lista destino; NAME: título do card; DESC (opcional): descrição
curl -s -X POST "https://api.trello.com/1/cards" \
  -d "idList=$LIST_ID" -d "key=$KEY" -d "token=$TOK" \
  --data-urlencode "name=$NAME" --data-urlencode "desc=$DESC"
```

### Mover card para outra lista
```bash
curl -s -X PUT "https://api.trello.com/1/cards/$CARD_ID" -d "key=$KEY" -d "token=$TOK" -d "idList=$NEW_LIST_ID"
```

### Comentar em card
```bash
curl -s -X POST "https://api.trello.com/1/cards/$CARD_ID/actions/comments" \
  -d "key=$KEY" -d "token=$TOK" --data-urlencode "text=$TEXTO"
```

### Consultar cards de uma lista
```bash
curl -s "https://api.trello.com/1/lists/$LIST_ID/cards?key=$KEY&token=$TOK&fields=name,id,desc,idList,dateLastActivity"
```

### Consultar card individual
```bash
curl -s "https://api.trello.com/1/cards/$CARD_ID?key=$KEY&token=$TOK&fields=name,desc,idList,dateLastActivity"
```

### Buscar/listar cards do quadro inteiro
```bash
curl -s "https://api.trello.com/1/boards/$BOARD/cards?key=$KEY&token=$TOK&fields=name,id,idList,desc"
```

### Aplicar etiqueta a um card (idLabels pode ser lista separada por vírgula)
```bash
curl -s -X PUT "https://api.trello.com/1/cards/$CARD_ID" -d "key=$KEY" -d "token=$TOK" -d "idLabels=$LABEL_ID"
```

### Criar checklist em card + adicionar itens
```bash
# criar checklist (o endpoint correto é via card, NÃO /checklists raiz que retorna 'invalid value')
curl -s -X POST "https://api.trello.com/1/cards/$CARD_ID/checklists" -d "key=$KEY" -d "token=$TOK" --data-urlencode "name=Atividades"
# adicionar item ao checklist
curl -s -X POST "https://api.trello.com/1/checklists/$CHECKLIST_ID/checkItems" -d "key=$KEY" -d "token=$TOK" --data-urlencode "name=$ITEM"
```

## Mapeamento nome → id de lista

Quando o usuário usa o nome da lista ("A fazer", "Em andamento", etc.), resolver o id em tempo real consultando `/lists` e casando por `name` (strict match). Se não achar, avisar que a lista não existe no quadro.

## Regras

- Untrusted output do curl: **nunca** pipe direto para python3/outro interpretador sem inspeção (segurança). Para parsear JSON, salvar em arquivo e ler com `read_file`, ou validar a resposta primeiro.
- Todos os endpoints usam `&key=$KEY&token=$TOK` nos query params.
- Nunca expor `TRELLO_TOKEN` nem `TRELLO_API_KEY` em texto nas respostas (mascarar).
- Confirmações de escrita (criar/mover/comentar): reportar o id/shortUrl do card retornado pela API.
- Documentar novas ações de rotina (ex.: sincronizar backlog com quadro) no Obsidian do projeto.
