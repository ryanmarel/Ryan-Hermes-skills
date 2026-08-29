---
name: frontend-visual-verification
description: Verify frontend visual/UI changes when lint/build do not prove CSS, layout, active states, responsiveness, or browser behavior. Use for React/Next.js dashboards, tables, filters, cards, and other UI refinements.
version: 1.0.0
author: Hermes manutencao profile
metadata:
  hermes:
    tags: [frontend, verification, css, browser-qa, react, nextjs]
    related_skills: [frontend-react-nextjs, frontend-browser-qa, verification-before-completion]
---

# Frontend Visual Verification

## Quando usar

Use quando a tarefa envolver mudança visual ou de interação em frontend, especialmente:

- cards, filtros rápidos, tabelas, dashboards ou gestão à vista;
- CSS, classes, estados ativos/inativos, responsividade ou destaque visual;
- mudança que `eslint` e `next build` podem aceitar mesmo se a UI não estiver correta;
- pedido do usuário para deixar a tela “mais visual”, “mais fácil de analisar” ou “mais intuitiva”.

## Objetivo

Não declarar que uma alteração visual está pronta apenas porque build/lint passaram. Build prova compilação; não prova que a tela ficou legível, que o filtro alterou a URL, que o contador mudou, nem que o card ativo ficou destacado.

## Fluxo recomendado

1. Identificar o comportamento visual esperado.
   - Exemplo: cards aparecem, contagens batem, filtro ativo destaca, URL muda, tabela reduz registros.

2. Rodar verificações técnicas normais.
   - `npm run lint`
   - `npm run build`
   - suite do projeto, se existir.

3. Validar no navegador quando houver app disponível.
   - Abrir a rota alterada.
   - Conferir console sem erros JS.
   - Clicar no elemento principal.
   - Conferir URL, contador, estado ativo e mudança de dados.
   - Usar screenshot/visão se legibilidade visual for parte do pedido.

4. Se a mudança principal foi CSS e não há teste automatizado cobrindo isso, criar verificação ad-hoc temporária.
   - Criar script em `/tmp` com prefixo `hermes-verify-`.
   - Checar presença das classes CSS e ligações TSX/HTML relevantes.
   - Executar e reportar saída real.
   - Remover o script temporário ao final.

5. Relatar com precisão.
   - Separar “lint/build passaram” de “verificação visual/ad-hoc passou”.
   - Não vender verificação ad-hoc como suite completa.

## Checklist rápido

- [ ] Build/lint/testes aplicáveis rodaram ou bloqueio foi informado.
- [ ] Página abre sem erro no navegador.
- [ ] Console sem erros JavaScript.
- [ ] Elementos visuais esperados aparecem.
- [ ] Interação principal foi testada, não só inspecionada.
- [ ] URL/estado/contador/dados mudam conforme esperado, se aplicável.
- [ ] CSS novo tem algum tipo de evidência: navegador/screenshot ou script ad-hoc.
- [ ] O relatório final diz exatamente o que foi verificado.

## Padrão de verificação ad-hoc

Use um script temporário quando precisar provar presença estrutural de CSS/TSX sem criar teste permanente:

```text
/tmp/hermes-verify-xxxx.py
```

O script deve:

- ler os arquivos alterados;
- procurar classes, chaves, atributos e textos críticos;
- imprimir lista de checks OK/FALHOU;
- retornar exit code `1` se algum check falhar;
- ser removido após execução.

## Armadilhas

- `patch` pode informar “No linter for .css files”; isso não é validação visual.
- `next build` compila a página, mas não prova legibilidade nem clique correto.
- Snapshot textual do navegador pode mostrar conteúdo, mas nem sempre comprova destaque visual; use screenshot quando o visual importar.
- Não registrar falhas transitórias como regra permanente. Se uma tentativa falhou e depois funcionou, salve o padrão útil de retry/verificação, não a falha.

## Referências

- `references/base-consolidada-filtros-visuais.md` — exemplo real de validação visual/ad-hoc em dashboard/tabela com filtros rápidos.
