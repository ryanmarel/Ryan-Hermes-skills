---
name: qa-automation-manutencao
description: Valida dev c/ testes/lint. Use ao concluir tarefa.
---

# qa-automation-manutencao

Valida o desenvolvimento antes de confirmar conclusão. Executa `qa-runner.sh` que roda:

1. Backend: compilação Python (py_compile)
2. Backend: testes pytest
3. Frontend: TypeScript type check (tsc --noEmit)
4. Frontend: ESLint
5. Frontend: build Next.js

## Workflow

Validar tudo:
```
bash /home/jm/.hermes/profiles/manutencao/scripts/qa-runner.sh all
```

Validar só backend:
```
bash /home/jm/.hermes/profiles/manutencao/scripts/qa-runner.sh backend
```

Validar só frontend:
```
bash /home/jm/.hermes/profiles/manutencao/scripts/qa-runner.sh frontend
```

Com modelo nemotron (opcional):
```
bash /home/jm/.hermes/profiles/manutencao/scripts/run-automation.sh qa-runner.sh all
```

## Quando usar

- Antes de confirmar conclusão de qualquer tarefa de desenvolvimento
- Após modificar backend (models, routers, services)
- Após modificar frontend (components, pages)
- Antes de fazer commit

## Regra para saída prematura

Se `qa-runner.sh` imprimir apenas o primeiro `[PASS]` e sair com código 1, a validação **não foi concluída**. Não interpretar isso como falha do código nem como QA completo. Execute diretamente os gates aplicáveis (`pytest`, `tsc --noEmit`, `eslint`, `next build`) e reporte separadamente falhas preexistentes da suíte/migrações.

## E2E Playwright no container frontend

O container frontend é Alpine (musl): o Chromium gerenciado pelo Playwright não
funciona e a porta mapeada 8636 não é alcançável de dentro do container (o app
escuta em 3000). Rodar E2E exige injetar env:

```bash
docker compose exec -T frontend env \
  PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH=/usr/bin/chromium \
  PLAYWRIGHT_BASE_URL=http://localhost:3000 \
  npm run qa:visual -- tests/<spec>.spec.ts
```

Sem esses env o teste falha com `net::ERR_CONNECTION_REFUSED` (baseURL 8636) ou
não lança navegador. Rodar apenas o spec alvo (multi-arquivo pode crashar o
Chromium do container).

## Regras

- QA deve PASSAR antes de marcar tarefa como completa.
- Se QA falhar, reportar o erro e NÃO marcar como concluído.
- Em ambientes sem Docker/build completo, executar ao menos o que for possível.
- O report final mostra: PASS/FAIL counts + resumo.
- Nunca executar pytest contra o banco PostgreSQL operacional. O `backend/tests/conftest.py` deve clonar o banco para `manutencao_oficina_pytest_<pid>`, apontar `DATABASE_URL` para a cópia e removê-la no encerramento.
- Após a suíte, verificar que o banco operacional não mudou e que não restaram bancos `manutencao_oficina_pytest_%`.
- Atualização de dependências frontend exige três gates: ESLint sem warnings, build Next.js e `npm audit --audit-level=high` com zero vulnerabilidades.
- Após reconstruir imagem frontend, confirme a versão realmente carregada no container; volumes antigos de `node_modules` podem mascarar a nova imagem.

## Detalhes da Implementação

### Função `check()` — como funciona
O script `qa-runner.sh` define uma função `check()` que:
1. Imprime `[QA] Nome do teste...`
2. Executa o comando via `eval "$cmd"` redirecionando stderr para stdout
3. Se exit code = 0 → `[PASS]`, senão → `[FAIL]`
4. Contadores `pass`/`fail` incrementam

**Atenção**: comandos com pipe (`| tail -20`) mascaram o exit code real do
programa principal. O `set -euo pipefail` no topo do script garante que
pipes capturem falhas intermediárias também.

**Pitfall: pipelines without `pipefail` mask failures.** With `set -o pipefail`, a pipeline such as `pytest | tail -20` returns non-zero when `pytest` fails; without `pipefail`, it returns only the status of `tail`. Capturing output explicitly is still preferable because it preserves the real command status and makes the QA report easier to control:

```bash
check() {
  local name="$1"
  local cmd="$2"
  echo "[QA] $name..."
  local output
  output=$(eval "$cmd" 2>&1) && true
  local real_exit=$?
  echo "$output" | tail -20
  if [ $real_exit -eq 0 ]; then
    echo "[PASS] $name"
    ((pass++))
  else
    echo "[FAIL] $name"
    ((fail++))
  fi
}
```

### Import do venv
O backend check ativa o virtualenv se existir:
```bash
if [ -f "backend/.venv/bin/activate" ]; then
    source backend/.venv/bin/activate
fi
```
Sem isso, o Python do sistema pode não ter as dependências instaladas.

## Otimizações para Ambiente sem Docker
- Backend `py_compile` não precisa de banco — roda sempre
- Frontend `tsc --noEmit` e `next lint` não precisam de build completo
- Build Next.js (`next build`) é o mais pesado — pode falhar sem Docker
  rodando (depende do backend para SSR). Nestes casos, reportar como
  `[FAIL]` mas não bloquear a tarefa.