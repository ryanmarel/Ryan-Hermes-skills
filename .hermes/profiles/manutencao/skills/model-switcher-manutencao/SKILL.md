---
name: model-switcher-manutencao
description: Troca modelo deepseek/nemotron. Use pra automacao.
---

# model-switcher-manutencao

Alterna o modelo do profile manutencao entre `deepseek/deepseek-v4-flash` (padrão para desenvolvimento) e `nvidia/nemotron-3-ultra-550b-a55b:free` (gratuito, para automações pesadas).

## Por que alternar?

- **deepseek-v4-flash**: modelo pago (via OpenRouter). Usar para desenvolvimento normal
- **nemotron-3-ultra-550b:free**: gratuito, 1M de contexto. Usar para automações (documentação, QA, contexto) para economizar tokens pagos

## Workflow

Ver modelo atual:
```
bash /home/jm/.hermes/profiles/manutencao/scripts/switch-model.sh
```

Para nemotron (automações):
```
bash /home/jm/.hermes/profiles/manutencao/scripts/switch-model.sh nemotron
```

Voltar para deepseek (desenvolvimento):
```
bash /home/jm/.hermes/profiles/manutencao/scripts/switch-model.sh deepseek
```

## Automação completa (faz tudo + volta)

Para executar uma tarefa no nemotron e automaticamente voltar para deepseek:
```
bash /home/jm/.hermes/profiles/manutencao/scripts/run-automation.sh <comando>
```

Exemplo:
```
bash /home/jm/.hermes/profiles/manutencao/scripts/run-automation.sh generate-system-docs.py
```

## Quando usar

- Antes de executar automações pesadas (documentação, QA, geração de contexto)
- Para economizar tokens pagos do deepseek
- O script `run-automation.sh` faz a troca automática: liga nemotron, executa, volta

## Atenção

- No CLI, a troca de modelo só surte efeito na **próxima mensagem**
- Para efeito imediato na sessão atual, usar `run-automation.sh` (executa no shell, não no agente)
- Cron jobs usam o modelo configurado no profile

## Pitfalls Descobertos na Prática

### $HOME é redirecionado para o profile no CLI
Em sessões Hermes CLI, a variável `$HOME` aponta para `~/.hermes/profiles/<profile>/home/`
— não para o home real do usuário. Scripts que usam `$HOME/.hermes/profiles/manutencao/`
resolvem para `~/.hermes/profiles/manutencao/home/.hermes/profiles/manutencao/`,
um caminho inválido.

**Correção**: usar caminhos absolutos sempre que referenciar o profile:
```
PROFILE_DIR="/home/jm/.hermes/profiles/manutencao"
```
Em vez de:
```
PROFILE_DIR="$HOME/.hermes/profiles/manutencao"   # ERRADO no CLI
```

### A troca de modelo não é instantânea no agente
`switch-model.sh` altera o `config.yaml`, mas o agente em execução continua usando
o modelo com que foi iniciado. A troca só surte efeito na **próxima sessão** ou
**próxima mensagem** no CLI. Para executar algo no modelo alternado imediatamente,
usar `run-automation.sh` (que muda o config, executa no shell, e restaura).