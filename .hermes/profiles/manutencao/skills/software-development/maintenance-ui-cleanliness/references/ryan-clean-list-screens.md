# Ryan clean list screens

Session-derived examples for the Manutenção Oficina UI.

## Corrections observed

Ryan marked red boxes on operational equipment screens and said the system must be as clean as possible. The clutter he wanted removed included:

- duplicated topbar title on equipment list pages;
- global search in the topbar when the page already has a local search;
- hero block with badge and large title;
- duplicated card title;
- explanatory subtitles such as “Tela em formato de planilha...” or “Base de consulta...”;
- visible labels like “Pesquisa rápida”, “Pesquisa global”, and “Mostrar” when placeholders/select text were already clear;
- oversized secondary buttons such as `Limpar filtros` in dense filter toolbars.

## Working implementation pattern

- Remove visible duplicate titles/hero copy.
- Keep operational controls: search input, search button, clear button, export/sync/cadastrar actions, page-size selector.
- Replace visible redundant labels with `sr-only` spans to preserve accessibility.
- Prefer compact action text such as `Limpar`.
- Verify with source search for removed strings, `npm run lint`, `npm run build`, and route HTTP 200/browser check.
- Document in `docs/alteracoes_interface.md` and sync docs to Windows when the project requires it.
