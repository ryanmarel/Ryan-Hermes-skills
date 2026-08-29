---
name: frontend-profissional-anti-ia
description: Use when creating, redesigning, or reviewing frontend interfaces that must look professional, polished, and not AI-generated. Enforces design-read, anti-slop visual rules, implementation quality, visual QA, and final verification for React/Next/Vite/Tailwind or vanilla CSS projects.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [frontend, design, ui, ux, anti-ai-slop, visual-qa]
    related_skills: [design-taste-frontend, redesign-existing-projects, frontend-patterns, frontend-browser-qa, accessibility]
---

# Frontend Profissional Anti-IA

## Overview

Use esta skill para construir, refatorar ou auditar frontend com aparência profissional. O objetivo é evitar a estética de "programa feito por IA": layouts genéricos, gradientes roxo/azul, cards iguais, textos vagos, falta de estados, baixa atenção a responsividade e ausência de validação visual real.

A entrega só está pronta quando a interface foi implementada, rodada, vista no navegador e corrigida com base em evidência visual.

## When to Use

Use quando o usuário pedir:

- Criar landing page, dashboard, painel, app web, portfolio, tela de login ou página institucional.
- Melhorar visual de um projeto existente.
- Tirar "cara de IA", "cara de template", "cara genérica" ou "cara amadora".
- Refatorar frontend com React, Next.js, Vite, Tailwind, CSS Modules, styled-components ou CSS puro.
- Fazer QA visual de uma tela antes de entregar.

Não use sozinha para:

- Produto denso de dados sem UX definido. Combine com skills de dashboard ou design-system.
- Mudanças apenas backend.
- Copywriting puro sem implementação visual.

## Workflow Obrigatório

### 1. Ler o projeto antes de mexer

Antes de alterar qualquer arquivo:

- Identifique framework: Next, React/Vite, Vue, Angular, Laravel Blade, Django templates ou HTML/CSS puro.
- Identifique styling: Tailwind v3/v4, CSS Modules, Sass, styled-components, shadcn, Radix, MUI, Bootstrap, outro.
- Leia `package.json`, configuração de Tailwind/Vite/Next e componentes principais.
- Se for redesign, preserve rotas, labels de navegação, campos de formulário, eventos e funcionalidades existentes.

Critério de conclusão: stack e superfície principal foram identificadas e nenhuma dependência foi presumida sem verificar.

### 2. Declarar o Design Read

Antes de codar, defina mentalmente ou na resposta de trabalho:

`Reading this as: <tipo de tela> para <público>, com linguagem <vibe>, usando <sistema/estética>.`

Exemplos:

- `Dashboard NOC para operadores, linguagem compacta e alto contraste, sem decoração desnecessária.`
- `Landing B2B para compradores técnicos, linguagem limpa e confiável, estilo SaaS editorial.`
- `Login corporativo para ISP, linguagem dark-blue simples, card central e marca clara.`

Critério de conclusão: as escolhas visuais seguem o contexto, não um padrão genérico.

### 3. Escolher base visual correta

Preferência:

- Dashboard/enterprise: design system real quando existir, ou componentes próprios com tokens consistentes.
- Marketing/landing: Tailwind ou CSS com tokens próprios, sem depender do shadcn default.
- App interno: acessibilidade, densidade, legibilidade e estados acima de efeitos.
- Login: simples, claro, com marca, username/password, foco e erro bem definidos.

Nunca misture vários design systems sem motivo. Um projeto não deve parecer Material em um bloco, shadcn em outro e Bootstrap no footer.

Critério de conclusão: existe uma linguagem visual única para a página inteira.

## Anti-Tells de IA

Corrija ativamente estes sinais:

### Visual

- Gradiente roxo/azul genérico como hero ou fundo principal.
- Três cards iguais em linha como seção padrão.
- Tudo centralizado, simétrico e previsível.
- Inter como escolha automática de fonte quando o projeto permite algo melhor.
- Cards brancos com borda cinza e sombra genérica em toda seção.
- Emojis no lugar de ícones profissionais.
- Ícones misturados de bibliotecas diferentes.
- Imagens falsas feitas com retângulos de `<div>` simulando screenshot.
- `h-screen` em hero mobile. Use `min-h-[100dvh]`.
- Hero com CTA fora da primeira dobra.
- Seções alternando claro/escuro sem intenção.
- Badges, pills, dots coloridos e labels decorativos em excesso.

### Copy

- Evite: `Elevate`, `Seamless`, `Unleash`, `Next-gen`, `Revolutionize`, `Transform your business`, `Powerful insights`, `AI-powered platform` sem especificidade.
- Não use nomes placeholder: Acme, John Doe, Jane Smith, SmartFlow, Cloudly.
- Não invente métricas precisas como `99.99%`, `10x`, `48k` sem fonte.
- Não use em-dash como muleta visual. Prefira frases curtas com ponto, vírgula ou hífen normal.
- Texto visível precisa fazer sentido em português/inglês real, sem frase bonita mas vazia.

### Componentes

- Botões precisam de hover, active, focus visível e contraste AA.
- Formulário precisa de label real, helper opcional, erro abaixo do campo e validação.
- Estados obrigatórios quando aplicável: loading, empty, error, success.
- Tabelas ou listas longas precisam de hierarquia, agrupamento e densidade pensada.
- Navegação desktop deve caber em uma linha e ter altura controlada.

## Regras de Design Profissional

### Tipografia

- Use escala clara: display, heading, body, caption.
- Headline deve ter presença, mas caber no layout.
- Body com `max-width` aproximado de 60-70 caracteres.
- Use `text-wrap: balance` ou equivalente para títulos quando disponível.
- Números em dashboard: use tabular figures ou fonte mono.
- Evite serifa por padrão. Só use se o brief for editorial, luxo, patrimônio ou marca já pede.

### Cores

- Uma cor de acento principal por página.
- Neutros consistentes: não misture slate frio, stone quente e zinc sem critério.
- Nada de preto puro/branco puro como base principal se um off-black/off-white melhora profundidade.
- Contraste de texto deve ser verificado visualmente e, quando possível, com ferramenta.
- Light theme precisa legibilidade forte, não texto cinza claro em fundo claro.

### Layout

- Prefira CSS Grid para layouts complexos.
- Use container máximo: 1200-1440px em telas largas.
- Dê respiro, mas sem buracos vazios sem função.
- Em dashboards do usuário, prefira compacto, claro e verificável.
- Quebre padrões repetitivos: não repita o mesmo bloco com imagem/texto 5 vezes.
- Mobile precisa ser projetado, não apenas "deixar quebrar".

### Motion

- Motion precisa comunicar hierarquia, feedback ou transição. Não animar só para parecer moderno.
- Animate apenas `transform` e `opacity` por padrão.
- Respeite `prefers-reduced-motion`.
- Não use listener de scroll jogando estado no React a cada frame. Use Motion, IntersectionObserver, GSAP ScrollTrigger com cleanup, ou CSS scroll-driven animations.

## Implementação

### Antes de importar pacote

- Verifique `package.json`.
- Se não existir, instale explicitamente ou use alternativa existente.
- Não invente imports.

### React/Next

- Server Components por padrão quando possível.
- Componentes com interação/motion isolados com `'use client'`.
- Evite estado global sem necessidade.
- Não use `useState` para mouse/scroll contínuo. Use motion values ou refs.

### Tailwind

- Descubra versão antes de mexer em config.
- Tailwind v4 usa configuração diferente de v3.
- Não crie classes arbitrárias sem padrão. Se repetir, vire token ou componente.

### Sem Tailwind

- Crie tokens CSS: cores, radii, spacing, sombras, z-index, transições.
- Evite inline style salvo valores dinâmicos necessários.
- Use semântica HTML: `main`, `section`, `nav`, `article`, `aside`, `footer`.

## QA Visual Obrigatório

Depois de implementar:

1. Rode o projeto localmente.
2. Abra no navegador.
3. Capture a tela principal.
4. Verifique:
   - Texto cortado.
   - Overlap.
   - CTA quebrando linha.
   - Contraste fraco.
   - Espaço vazio excessivo.
   - Nav em duas linhas.
   - Hero maior que viewport sem necessidade.
   - Cards desalinhados.
   - Modal/dropdown fora da tela.
   - Mobile quebrado.
5. Corrija e recapture até ficar aceitável.

Critério de conclusão: a resposta final cita evidência real: comando rodado, URL local, teste/build e resultado do QA visual.

## Checklist Final

- [ ] Stack e dependências verificadas.
- [ ] Design Read definido.
- [ ] Linguagem visual única.
- [ ] Sem gradiente roxo/azul genérico.
- [ ] Sem três cards iguais como solução preguiçosa.
- [ ] Fonte, cor, radii e sombras consistentes.
- [ ] CTA legível, sem wrap no desktop.
- [ ] Estados loading/empty/error quando aplicável.
- [ ] Sem copy clichê ou placeholder.
- [ ] Sem métricas inventadas.
- [ ] Acessibilidade básica: labels, alt, focus, contraste.
- [ ] Responsivo verificado.
- [ ] Build/lint/test rodado quando disponível.
- [ ] Página aberta e inspecionada visualmente.
- [ ] Problemas visuais corrigidos antes de declarar pronto.

## Pitfalls Comuns

1. **Só trocar cor e chamar de redesign.** Redesign profissional mexe em hierarquia, ritmo, estados e conteúdo visual.
2. **Adicionar biblioteca visual sem customizar.** shadcn, MUI ou Bootstrap no default continuam com cara genérica.
3. **Não abrir o navegador.** Frontend não verificado visualmente não está pronto.
4. **Copiar estética de landing para dashboard.** Dashboard precisa legibilidade, densidade e operação rápida.
5. **Ignorar o gosto do usuário.** Para dashboards de monitoramento, o usuário prefere compacto, alto contraste, pouco filler e validação visual real.
