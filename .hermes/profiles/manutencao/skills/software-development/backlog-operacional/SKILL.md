---
name: backlog-operacional
description: Use for the manutenção-oficina Backlog/PCM module.
tags: [backlog, pcm, maintenance, import, staging, audit, rbac, manutencao-oficina]
---

# Backlog Operacional (módulo de manutenção PCM)

Padrões comprovados ao implementar o módulo Backlog do sistema manutenção-oficina
a partir de `TABELA BACKLOG.xlsx` (aba `BD`). Use como guia para o domínio
pai+itens, importação controlada, auditoria, RBAC e frontend, e principalmente
para NÃO repetir as armadilhas da primeira implementação.

## Modelo de domínio: Backlog PAI + itens

- **Um Backlog principal = um problema/necessidade do equipamento**; contém
  vários itens de peça/serviço.
  - headers: `numero` único (`BLG-#####`), `equipamento_id`, OS interna opcional
    (FK RESTRICT) + `os_referencia_externa`, `problema`, `cor`/`cor_origem`,
    `tipo_resumo` derivado dos itens (`PECA`/`SERVICO`/`MISTO`), `prioridade`,
    `etapa`, `situacao`, responsáveis PCM/baixa, datas, `origem`, auditoria.
- **Item operacional**: `backlog_id` FK CASCADE, `tipo` (`PECA`/`SERVICO`),
  `peca_id` FK SET NULL, `codigo_referencia` + `codigo_protheus` SEPARADOS,
  `sa`, `rms`, datas chegada/retirada/programação/aplicação, `mecanico`,
  `status`, `motivo_cancelamento`.
- **Conclusão (baixa)**: só quando todos os itens são
  `APLICADO`/`CONCLUIDO`/`CANCELADO`; item pendente → `409 'Existem itens
  pendentes'`. Aplicar/concluir exige mecânico + data; cancelar exige motivo.
- **Catálogo (peca_catalogo)**: default `status='CANDIDATA'` (não ATIVO) para
  peças recém-importadas; `ATIVO/INATIVO/CANDIDATA`; inativação em vez de
  exclusão (nunca DELETE); dois códigos com constraints únicas separadas.

## Importação controlada (RAW → staging → revisão → confirmação)

- Agrupar linhas por `TAG + PROBLEMA + OS` (`build_group_key` = SHA-256 do
  normalizado). Linhas **sem PROBLEMA** ficam na fila de revisão; define-se
  problema/OS/COR em lote antes de promover.
- `preview` NUNCA cria backlog oficial nem peça; só persiste arquivo/aba/linha
  raw + staging com `status_revisao` e `mensagens_validacao` (severidade
  `BLOQUEADOR`/`REVISAO`). Promoção é ação explícita com diálogo de contagens.
- Confirmação em **uma transação** com `SELECT ... FOR UPDATE` das linhas,
  resolução de equipamento/OS sem inventar, reuso de peça (cria `CANDIDATA`
  `origem=IMPORTACAO`), `ImportHistory`, rollback integral.
- Reimportar NUNCA atualiza dados oficiais já criados (preserva edição manual).

## Armadilhas da primeira implementação (NÃO repetir)

### 1. `BLG-` com `SELECT max(numero)+1` é race
Full-scan O(n) por criação + sem retry: duas criações simultâneas leem o mesmo
max e só a segunda cai na unique (IntegrityError não tratado → 500). Usar
sequence/serial ou retry-on-conflict. Registrar como pendência antes de expor
criação simultânea em produção.

### 2. Trigger append-only X `ON DELETE SET NULL`
Histórico append-only (trigger rejeita UPDATE/DELETE) faz a FK `usuario_id` com
`ON DELETE SET NULL` FALHAR ao apagar o usuário/pai referenciado (dispara um
UPDATE). Workaround: **desativar** (`is_active=False`) usuário/registro que
assinou histórico; para itens use `situacao=CANCELADO`. No `conftest`, use um
`_delete_user_safely` que desativa em vez de falhar o teardown.

### 3. Staging idempotente com VERSIONAMENTO
Unique integral legada `(origem_planilha, origem_aba, linha_origem)` IMPEDE
reimportar uma versão nova do mesmo arquivo/linha. Substituir por DOIS índices
únicos parciais em `importacao_linha_raw_id`:
- `unique importacao_linha_raw_id WHERE importacao_linha_raw_id IS NOT NULL`
- `unique (origem_planilha, origem_aba, linha_origem) WHERE importacao_linha_raw_id IS NULL`
Confirmação duplicada → zero registros novos.

### 4. Responsável só como `#id` sem endpoint de usuários
Sem `GET /users`, id→nome não resolve; exibir `#id` e documentar, não inventar.

### 5. `npm run lint` falha em `playwright-report/` minificado
`next build` passa, mas `eslint .` retorna exit 1/186 erros nos assets
minificados do Playwright. Adicionar `playwright-report/**`, `test-results/**`,
`reports/**` aos `ignores` do eslint (isso é CI gate legítimo, não defeito de
código-fonte).

## Coluna G: separar nome + código de referência

`MANGUEIRA   - 2302781` → regex `^(?P<name>.+?)\s+-\s*(?P<code>\d+)\s*$`
→ (`MANGUEIRA`, `2302781`), SEM quebrar nomes com hífen como `ANEL O-RING`.
`normalize_part_code` = só alfanuméricos MAIÚSCULOS (remove separadores),
determinística para referência e Protheus.

## Export CSV do Backlog

delimiter `;` (Excel BR), BOM UTF-8, `Content-Disposition: attachment`;
`safe_spreadsheet_cell` prefixa `'` quando a célula inicia com `=`, `+`, `-`,
`@` (anti-fórmula CSV injection) — aplicar a TODAS as células. Exportar o
conjunto filtrado COMPLETO (reativar query da listagem, SEM paginação).

## RBAC / anti-IDOR nas rotas

Leituras = autenticado; escrita cadastral = admin/pcm; transição de item
(aplicação) = admin/pcm/mecanico; baixa = admin/pcm/inspetor. Anti-IDOR:
detalhe/histórico/item de outro backlog → 404 (não 403); OS de outro
equipamento → 409. Whitelist de ordenação; SQL parametrizado; `require_roles`
reutilizável; nunca gravar JWT/cookie no histórico (só campos funcionais).

## Frontend

Backlog é área principal com SUBMENU (7 subáreas: Visão Geral, Todos os
Backlogs, Acompanhamento, Aplicação e Baixa, Importar Planilha, Base de Peças,
Histórico) — não entradas principais. Cliente `credentials:'include'`, nunca lê
token do JS, `URLSearchParams`, helper de erro→mensagem operacional. Fila de
exceção deve espelhar 1:1 a API `atencao` (não fabricar fila que a API não
entrega; declarar omissões).
