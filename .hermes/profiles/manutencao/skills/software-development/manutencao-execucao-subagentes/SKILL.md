---
name: manutencao-execucao-subagentes
description: "Execute planos de manutenção via subagentes, sem Git."
tags: [manutencao, subagents, sdd, no-git, review, tdd]
---

# Execução de planos via subagentes — sem Git

## Quando usar

Use quando o plano de implementação do sistema de manutenção (`docs/superpowers/plans/YYYY-MM-DD-<feature>.md`) for executado por subagentes sequenciais. O usuário **proíbe operações Git** e quer trabalho exclusivamente local. Cada tarefa é executada por um implementador, revisada por um revisor independente e, se necessário, corrigida por um fixer antes de avançar.

Difere do `superpowers:subagent-driven-development` (bundled) porque:
- não há worktree, commit nem `git diff`;
- entregas e pareceres são arquivos Markdown;
- o controle de progresso usa um ledger `.superpowers/sdd/progress.md`;
- implementadores podem append ao ledger, exigindo reload antes de escrever.

## Restrições obrigatórias

- NUNCA executar `git add/commit/checkout/reset/push/merge/switch`. Nem para revisar.
- Antes de editar arquivo existente, criar backup timestampado: pasta `backend/backups/task-N-<stamp>/` modo `700`, arquivos modo `600` (`install -d -m 700 ...` e `install -m 600 ...`).
- pytest usa clone `manutencao_oficina_pytest_<pid>`, nunca o banco operacional. Conferir zero clones após a suíte.
- Após `alembic upgrade head` local, só aplicar depois de suite/roundtrip aprovados no clone. Nunca `downgrade` no banco operacional.
- `python3 scripts/sync-documentacao-windows.py` ao final de cada tarefa que mexe em docs.
- Migração já aplicada não é reescrita: corrigir com migration follow-up (`00XX_<nome>.py`, `down_revision` apontando para a head).

## Artefatos por tarefa (em `.sdd/` ou `.superpowers/sdd/`)

- `task-N-brief.md` — recorte do plano para a tarefa N (única fonte de requisitos do implementador).
- `task-N-report.md` — relatório do implementador (arquivos, backup, RED/GREEN, comandos/saídas reais, preocupações).
- `task-N-review.md` — parecer do revisor (dois veredictos: conformidade E qualidade; achados Critical/Important/Minor).
- `progress.md` — ledger.

## Workflow por tarefa

1. Gerar o brief. **Pitfall:** o script oficial `scripts/task-brief PLAN_FILE N` procura `### Task N:` em inglês; falha em planos com `### Tarefa N:`. Extrair o recorte com `re.search` em Python desde a heading `### Tarefa N:` até a próxima heading, e escrever em `task-N-brief.md`. (Fazer isso uma vez por plano; NÃO deixar o implementador ler o plano inteiro.)
2. Delegar implementador com: onde a tarefa se encaixa, caminho do brief como "sua fonte de requisitos", resolução de ambiguidades, caminho do report e contrato de retorno (status DONE/DONE_WITH_CONCERNS/BLOCKED + resumo de testes + preocupações). Orientar a fazer backup do arquivo existente antes de editar.
3. Ao voltar: **ler `task-N-report.md`** — o resumo do agente é self-report e pode omitir detalhe; a evidência real está no report. Verificar saídas críticas (parou com `pg_restore` ausente → validar dentro do container `db`; contagens; `alembic current`).
4. Delegar revisor independente com caminhos do brief/report/arquivos/backups e a lista de pontos concretos de risco. Revisor NÃO modifica código nem repete suíte sem dúvida. Produz `task-N-review.md` com veredictos.
5. Se CHANGES_REQUIRED → delegar fixer com TODOS os achados Critical/Important de uma vez (rápido; não um fix por achado). O fixer também refluxa RG para cobrir os contratos exigidos. Reenviar ao revisor só com evidência dos testes cobrindo cada fix.
6. Aprovar → append uma linha no ledger. **Pitfall:** implementadores podem ter append ao ledger; sempre `read_file` do ledger ANTES de gravar e reescrever inteiro, senão gera linha duplicada da mesma tarefa.
7. Registrar pendências de revisões futuras (ex.: `Important` sem retry de número BLG) no ledger como `PENDÊNCIA REGISTRADA`, mesmo quando não bloqueiam a tarefa atual.

## Truncamento por limite de iterações do subagente

Quando o resultado do subagente chegar como `TRUNCATED`/`hit max_iterations`/`HTTP 429`, NÃO assumir que tudo falhou nem que nada foi feito:

1. Verificar arquivos no disco (`ls`, `alembic current`, `grep` por símbolos esperados). Frequente: o código foi escrito, só não rodou/applicou. Ex.: migration 0022 completa, models/testes ok, mas head ainda em 0021.
2. Reenviar um subagente focado e curto só para "aplicar e validar": rodar RED/GREEN, suite, roundtrip descartável, `alembic upgrade head`, atualizar report.
3. O subagente continuar pode ter sido causado por 429 (rate limit); reenviar com escopo menor também reduz chamadas.

## Desconfiar de self-report do subagente

- "aprovado", "concluído", "suite verde" no resumo não prova; validar ler o report e, ponto crítico, rodar verificação read-only independente (SQL de contagem, `alembic current`, `sha256sum -c` do backup).
- Se o revisor executar a suíte e bater com o report, melhor.
- Backups: conferir permissões com `stat` (dir 700, arquivo 600) e validar integridade (`pg_restore --list` no container, `sha256sum -c`).

## Mudanças fora de escopo do implementador (investigar, não assumir)

O implementador pode criar/altera arquivos fora da lista "**Arquivos:**" da tarefa. Caso clássico visto em sessão: implementador da tarefa criou UMA nova migration (`00XX_...py`) e campos no `models.py` que não estavam no brief — sem backup dedicado da migration nova. NÃO rejeitar cegamente nem aceitar cegamente:

- Instruir o revisor a comparar o que mudou contra a lista de arquivos do brief.
- Se a mudança for necessária para o requisito (ex.: auditoria de COR exigia coluna `cor_origem`/`cor_justificativa` no staging e não existia), é justificada — registrar no ledger que a migration extra foi validada como necessária.
- Migration nova recém-criada não aplicada ainda pode ser ajustada; se já aplicada no operacional, corrigir com follow-up (regra de quebra de pipeline existente).
- Atualizar o plano (`### Tarefa X:` seção Arquivos) com a migration extra para não dessincronizar.

## Fase frontend (E2E Playwright + lint/build)

Quando o plano entra na parte de frontend (rotas, telas, componentes), o mesmo fluxo de subagentes/revisão vale, mas os gates são E2E Playwright, `npm run lint` e `npm run build` no container `frontend`:

- **E2E no container Alpine** precisa (documentar no report): `PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH=/usr/bin/chromium` e `PLAYWRIGHT_BASE_URL=http://localhost:3000` (o container expõe 3000; 8636 é o host Windows). Rodar com `docker compose exec -T frontend npm run qa:visual -- tests/<file>.spec.ts`.
- **Não depender do banco operacional no E2E**: mockar `/api/v1/auth/me` e as rotas de API no `beforeEach` com `page.route()`/interceptação determinística. O auth resolve mockando `/auth/me` como admin (mesma convenção dos specs `qa-visual` existentes) — sem credencial nova/hardcoded. Criar fixture XLSX/sintética em memória; nunca o arquivo corporativo real na suíte.
- **`npm run build` verde NÃO prova `npm run lint` verde.** Revisor de frontend deve rodar E2E + lint + build. Caso clássico: implementador reporta "lint exit 0", revisor reproduz e acha `exit 1` por `playwright-report/` (assets minificados) fora dos `ignores` do `eslint.config.mjs`. Fix duradouro: adicionar `playwright-report/**`, `test-results/**`, `reports/**` ao bloco `ignores` do `frontend/eslint.config.mjs` (preservando `.next/**`, `node_modules/**`), com backup 600 do config antes. Isso destrava o gate de lint da tarefa final sem tocar código-fonte.
- Testes E2E de navegação de OUTRAS áreas podem falhar por falta de sessão (redirect `/login`) quando não mockam `/auth/me` — é falha de setup do teste legado, não regressão da sua mudança aditiva; investigar causa por teste (mudança aditiva byte-idêntica ao backup + CSS escopado = sem mecanismo causal).
- Subrotas novas do submenu podem ficar como link visível sem `page.tsx` até a tarefa que constrói a tela — não é bug; registrar como pendência no ledger.

## pytest pode recorrer em `backend/backups/`

Quando se faz backup de arquivos de teste (ex.: `conftest.py`, `test_*.py`) em `backend/backups/`, o pytest recursa nessa pasta e quebra a coleta (ImportError / coleta de cópias estale). Preventivo: adicionar (ou assegurar) na raiz do projeto `pytest.ini` com `norecursedirs = backups` (ou equivalente; garantir que itens de testes do revisor não reapareçam na coleta).

## Pontos que revisores costumam achar (checklist)

- Rota de escrita sem `require_roles` (RBAC) — provar com JWT real HTTP (401 anônimo, 403 errado, 404 para recurso de outro dono anti-IDOR).
- Fronteiras públicas/protegidas de auth (`/auth/me` protegido, `/login` público).
- Auto-auth do monkeypatch pode mascarar falha de auth → teste de auth deve usar marker/disable de auto-auth.
- Monotônica de número com `max+1` + `SELECT` full-scan sem retry = race → registrar pendência de usar sequence/retry-on-conflict.
- Constraint única legada x idempotência por versão de arquivo → índices únicos parciais (`WHERE importacao_linha_raw_id IS NOT NULL`) e default seguro (`CANDIDATA`, não `ATIVO`).
- Histórico append-only via trigger postgres bloqueia `ON DELETE SET NULL` de usuário → teardown de testes deve desativar usuário, não excluir; produção não pode deletar usuário com histórico.
- Default segura: peça nova entra como `CANDIDATA`, não `ATIVO`.
- Testes comportamentais que criam dados com FK RESTRICT + trigger append-only não conseguem limpar no clone descartável — não fazem rollback completo entre runs; evitar assertar contagem-zero dessas tabelas se outro teste semeou nelas.

## Verificação final da tarefa

- suíte focada e suíte completa verde;
- `compileall` / lint / build conforme escopo;
- zero clones pytest;
- banco local sem alteração indevida (contagens);
- cabeçalhos de dados em MAIÚSCULAS e rótulos conforme domínio;
- documentação sincronizada com Windows.

## Pitfalls de infra nos gates finais (não confundir com defeito de código)

Quando a tarefa final (T16-style) roda os gates, dois falsos positivos de infra
podem surgir e ser mal-atribuídos ao código — sempre distinguir antes de reabrir
a tarefa:

1. **`scripts/test-all.sh` falha no `docker compose run`** — o script usa
   `docker compose run --rm backend pytest`, mas um container novo de `run`
   executa com um usuário sem permissão de leitura sobre o `/app/backend/
   tests/conftest.py` bind-mountado → `PermissionError: [Errno 13]`. Isso é
   infra, não código; a suíte passa normalmente com o container em execução
   via `docker compose exec -T backend pytest -q`. Use `exec -T` para o pytest
   e para `npm run lint`/`npm run build` do frontend. NÃO alterar o script nem
   permissões; registrar como limitação de infra e rodar com `exec`.
2. **Playwright E2E cold-start crash do Chromium no container** — falhas
   intermitentes na suíte de QA podem ser crashes de inicialização do navegador
   (log: `Internal Vulkan error (-7)`, `VK_KHR_surface`, `Target crashed` /
   timeout em `page.setup`), que matam o teste ANTES de qualquer asserção.
   Não é regressão de código. Distinguir crash-de-carga de falha-de-asserção;
   re-rodar o spec (ou só rodar o spec alvo) antes de concluir que quebrou.
   Para tal QA em container, costuma ser necessário rodar apenas o spec-alvo e
   fornecer `PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH` / `PLAYWRIGHT_BASE_URL`
   coerentes com o container.
