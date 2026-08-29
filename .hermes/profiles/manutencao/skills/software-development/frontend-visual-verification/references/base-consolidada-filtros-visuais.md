# Exemplo: filtros visuais em Base Consilidada

## Situação

Uma tela de tabela/dash precisava ficar mais visual para análise. Foram adicionados cards clicáveis de filtros rápidos com contagens, estado ativo, URL persistida e coluna de pendências em etiquetas.

## O que validar

Além de lint/build, validar comportamento de UI:

- Os cards aparecem acima da tabela.
- As contagens exibidas batem com os dados da API/base carregada.
- Ao clicar em um card, a URL recebe `qf=<filtro>`.
- O contador “Exibindo após filtros” muda para a quantidade esperada.
- O contador “Filtros ativos” sobe para `1`.
- O card ativo recebe destaque visual.
- A tabela mostra somente os registros filtrados.
- Console do navegador não possui erros JS.

## Verificação ad-hoc usada

Quando houve alerta de que CSS não tinha lint próprio, foi útil criar script temporário em `/tmp` com prefixo `hermes-verify-` para conferir presença estrutural dos pontos críticos.

Checks úteis para esse tipo de script:

- CSS contém `.quick-filter-panel`.
- CSS contém `.quick-filter-card`.
- CSS contém `.quick-filter-card.active`.
- CSS contém tons/variações como `.danger`, `.warning`, `.info`.
- CSS contém classes de pills/etiquetas.
- TSX contém o parâmetro de URL (`qf` no exemplo).
- TSX contém todas as chaves dos filtros rápidos.
- TSX contém `aria-pressed` ou equivalente acessível.
- TSX formata números em `pt-BR`, quando a UI for para Ryan/BR.

## Como reportar

Relatório final deve separar evidências:

```text
Build/lint/testes:
- npm run lint: OK
- npm run build: OK

Validação no navegador:
- rota abriu
- card X clicado
- URL ficou com qf=X
- Exibindo após filtros = N
- console sem erros

Verificação ad-hoc CSS/TSX:
- script temporário /tmp/hermes-verify-xxxx.py
- checks executados: N
- falhas: 0
- script removido
```

## Lição principal

Mudança visual precisa de evidência visual ou estrutural própria. Não confiar só em compilação para afirmar que a tela ficou boa para análise.
