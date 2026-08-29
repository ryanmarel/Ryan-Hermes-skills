# Popovers de filtro em tabelas roláveis

## Sintoma

Menus das primeiras colunas aparecem cortados, atrás da coluna fixa ou sob cabeçalhos vizinhos. Aumentar apenas o `z-index` do menu não resolve quando ele permanece dentro de um ancestral com `overflow: auto` ou de um stacking context criado por cabeçalhos sticky.

## Padrão validado

1. Guarde o botão acionador (`event.currentTarget`) junto com a coluna aberta.
2. Renderize o popover com `createPortal(..., document.body)`.
3. Use `position: fixed` e derive `left/top` de `anchor.getBoundingClientRect()`.
4. Limite horizontalmente com margem mínima de viewport.
5. Coloque abaixo quando couber; caso contrário, acima; como último recurso, limite verticalmente.
6. Recalcule em `resize` e em `scroll` com captura (`addEventListener('scroll', fn, true)`) para abranger rolagem da tabela e da página.
7. Defina `max-width` e `max-height` relativos à viewport, com rolagem interna quando necessário.
8. Remova os listeners no cleanup.

## Cabeçalhos clicáveis

O rótulo longo não pode empurrar o botão para fora da célula:

```css
.filter-trigger { display: flex; min-width: 0; }
.filter-trigger > span { min-width: 0; overflow: hidden; text-overflow: ellipsis; }
.filter-trigger > button { flex: 0 0 auto; }
```

Para campos operacionais importantes, prefira largura explícita suficiente para manter o rótulo completo em vez de aceitar truncamento permanente.

## Teste Playwright recomendado

Percorra todos os botões `Filtrar ...`, role cada um para a área visível, clique sem `force`, e valide:

- menu visível;
- retângulo inteiro dentro da viewport;
- nenhum ancestral do menu reduz sua área visível por `overflow`;
- `document.elementFromPoint()` em ponto interno retorna o menu ou descendente;
- Escape fecha o menu antes de testar a próxima coluna.

O clique deve ser normal: se Playwright relata que outro cabeçalho intercepta o ponteiro, isso revela um problema real de largura/overflow do trigger, não um motivo para usar `force: true`.
