# Diagnóstico de filtros de colunas

## Sintomas e causas

- **POSSE sem valores / 422**: a coluna visual pode usar `posse`, enquanto o backend aceita `modalidade_posse`. Fazer o mapeamento antes de montar a URL.
- **Busca só encontra alguns valores**: o menu carregou uma lista limitada e filtrou localmente. Enviar o texto digitado no parâmetro `busca` do endpoint de valores.
- **Valores de outra tela aparecem**: o endpoint foi chamado sem `origem_aba`, posse ou obra. Reaplicar o mesmo escopo da listagem.
- **Valores trocam depois de mudar de coluna**: requisições concorrentes não foram canceladas. Usar `AbortController` e uma chave de requisição.
- **Menu parece vazio após abrir**: o estado ainda contém valores da coluna anterior ou a resposta atual não foi identificada. Renderizar lista somente quando a chave da resposta corresponder à chave atual.

## Fluxo de verificação

1. Abrir o filtro e registrar a URL final no Network/Playwright.
2. Confirmar que o nome do campo está no allowlist do backend.
3. Confirmar `origem_aba`, `modalidade_posse`/obra e `busca` quando aplicáveis.
4. Verificar status HTTP e corpo `{field, total, values}`.
5. Trocar rapidamente de coluna e confirmar que a resposta antiga não sobrescreve a atual.
6. Rodar o teste Playwright que abre todos os menus e verifica visibilidade/on-top.

## Implementação de referência

```tsx
const filterField = columnKey === 'posse' ? 'modalidade_posse' : columnKey;
const controller = new AbortController();
const requestKey = `${source}|${columnKey}|${search}`;
fetch(url, { signal: controller.signal });
// no retorno: atualizar valores e requestKey juntos
// no cleanup: controller.abort()
```

O backend deve filtrar o read model pelo escopo antes de extrair valores distintos, mantendo a relação/lista e o menu consistentes.
