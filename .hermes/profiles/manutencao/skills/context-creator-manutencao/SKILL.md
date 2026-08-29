---
name: context-creator-manutencao
description: Gera ctx do projeto em home/. Use antes de dev pra preparar.
---

# context-creator-manutencao

Gera um snapshot consolidado do estado atual do projeto para preparar o agente antes de iniciar desenvolvimento. Executa `generate-context.sh` que:

1. Lê README.md do projeto
2. Lê AGENTS.md (regras do Hermes)
3. Extrai seções principais de `docs/estrutura_completa_sistema.md`
4. Lista todos os documentos disponíveis em `docs/`
5. Verifica modelo atual do Hermes
6. Mostra status do Git (branch e arquivos modificados)

## Workflow

Gerar contexto:
```
bash /home/jm/.hermes/profiles/manutencao/scripts/generate-context.sh
```

O resultado vai para `~/.hermes/profiles/manutencao/home/contexto-projeto.md`.

Com modelo nemotron:
```
bash /home/jm/.hermes/profiles/manutencao/scripts/run-automation.sh generate-context.sh
```

## Quando usar

- Antes de iniciar qualquer sessão de desenvolvimento
- Ao mudar de tarefa/módulo
- Quando o agente parecer sem contexto do projeto
- Cron job pré-sessão

## Como consumir o contexto

O arquivo gerado fica em `home/contexto-projeto.md`. Use `read_file` para carregá-lo:

```
read_file /home/jm/.hermes/profiles/manutencao/home/contexto-projeto.md
```

## Output

```
Contexto salvo em: /home/jm/.hermes/profiles/manutencao/home/contexto-projeto.md
```

## Notas Técnicas

### Caminho absoluto vs $HOME
O script `generate-context.sh` usa `/home/jm/.hermes/profiles/manutencao/home/`
diretamente — nunca `$HOME/.hermes/...`. Em sessões Hermes CLI, `$HOME` é
redirecionado para o diretório home do profile, o que quebraria a referência.

### Como o Hermes consome este contexto
1. Execute `generate-context.sh` (via bash ou run-automation.sh)
2. Carregue o arquivo no agente:
   ```
   read_file /home/jm/.hermes/profiles/manutencao/home/contexto-projeto.md
   ```
3. O conteúdo inclui: README, AGENTS.md, estrutura do sistema, docs disponíveis,
   modelo atual e status Git — informação suficiente para iniciar desenvolvimento
   sem perguntar "qual é o projeto?"