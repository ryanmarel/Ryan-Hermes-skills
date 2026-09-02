# Executar um plano de implementação por subagentes sequenciais SEM Git

Quando o usuário aprova um plano (writing-plans) e escolhe "execução por subagentes, uma tarefa por vez, com revisão entre etapas" mas **proíbe operações Git**, o fluxo funciona em background com `delegate_task`, sem worktree/commit. Protocolo validado nesta sessão para o módulo Backlog (16 tarefas, T4–T13 executadas deste jeito).

## Loop controlador por tarefa

1. **Extracto do brief manualmente.** O script `superpowers/.../scripts/task-brief PLAN_N` espera cabeçalho `### Task N` (inglês). Para planos em PT com `### Tarefa N:`, ele falha ("no heading matching 'Task 1'"). Extraia o brief com `read_file` do plano + regex na faixa `^### Tarefa N:` até `^### Tarefa N+1:` e grave em `.superpowers/sdd/task-N-brief.md`. Cada implementador lê SÓ o seu brief (nunca o plano inteiro).
2. **Backup 700/600 antes de editar.** Para cada arquivo existente que será alterado: `install -d -m 700 <dir> && install -m 600 <file> <dir>/`. Arquivos novo (service/router/test novos) não têm original, logo não precisam backup.
3. **Dispatch** com contexto autocontido, projeto, restrições (sem Git, banco local intacto, pytest usa clone `manutencao_oficina_pytest_<pid>`), resolução de ambiguidades e caminho do relatório `.superpowers/sdd/task-N-report.md`. Retorno restrito a `DONE/DONE_WITH_CONCERNS/BLOCKED`, resumo de testes e preocupações.
4. **Revisão independente** por subagente separado lendo brief+report+código+backups, com dois veredictos (conformidade + qualidade). Parecer em `.superpowers/sdd/task-N-review.md`.
5. **Aprovação requere a re-review positiva.** Achados Critical/Important -> dispatch de corretor; depois re-review. Minor não bloqueia, registre no ledger.
6. Marque a tarefa no `.superpowers/sdd/progress.md` e no `todo`.

## Pitfalls do ledger compartilhado

- **Implementadores editam o próprio progress.md.** Subagentes implementadores (não revisores) costumam acrescentar a própria linha de resumo em `.superpowers/sdd/progress.md` ao concluir. Quando o controlador também escreve, o ledger fica duplicado (mesma tarefa 2 linhas). Corrija **relendo o arquivo antes de escrever** e gravando o bloco consolidado de uma vez, não anexando cegamente.
- O `write_file` avisa: "modified by sibling subagent ... re-read before writing". Confie no aviso e releia.
- O ledger é a memória de recuperação pós-compactação; mantenha-o densamente: nº da tarefa, testes focados/completos, contagens, e achados não bloqueantes registrados.

## Pitfalls dos subagentes

- **Alteração fora de escopo pode ser justificada.** Revisores podem apontar que o implementador mexeu em arquivo não listado (ex.: `models.py` + migration `0023` para auditr COR que o brief exigia mas não documentou). Antes de rejeitar, o controlador deve ler o diff/justificativa; se espelhar campo já existente no domínio e for necessário, é aceitável e o Minor de "plano não reflete schema" vai ao ledger. Não descartar sem olhar, mas também não aprovar mudança que fuja ao requisito.
- **Ciclos RED→GREEN legítimos revelam bugs de isolamento reais** (ex.: dados de teste vazando do schema compartilhado, usuário de histórico preso pela trigger append-only que impede DELETE com `ON DELETE SET NULL`). Corrigir o `conftest` (`_delete_user_safely` desativa em vez de apagar quando referenciado), não ignorar o teardown.
- **Dependência pendência registrada em tarefa futura.** Quando o revisor acha concorrência/race que não cabe no escopo (ex.: número `BLG-` via `max+1` sem retry), registre no ledger como pendência explícita para resolver antes de expor em produção, e prossiga.
- Modal/provedor pode trocar no meio com aviso ("model was just switched..."). Ajuste a auto-identificação; não perca o estado.

## Artefatos por tarefa

```
.superpowers/sdd/task-N-brief.md     # requisitos isolados (implementador lê primeiro)
.superpowers/sdd/task-N-report.md    # implementador: arquivos/testes/comandos/saidas/preocupações
.superpowers/sdd/task-N-review.md    # revisor: veredictos conformidade+qualidade, achados
.superpowers/sdd/progress.md         # ledger de recuperação (uma linha por tarefa)
backend/backups/task-N-<stamp>/      # backups 700/600 dos arquivos existentes editados
```

## Segurança de banco

- Nunca `alembic downgrade` no banco operacional local; roundtrip de migrations só em banco PostgreSQL descartável separado.
- Aplicar `alembic upgrade head` local SOMENTE após suite + roundtrip aprovados; conferir `alembic current` no head e contagens operacionais preservadas (ex.: `backlog=0, peca_catalogo=0`) e zero clones `*_pytest_*`/`*_roundtrip_*`.
- Preview de importação que cria stagem nunca toca `backlog`/`peca_catalogo` oficiais; confirmar contagens do banco local.
