# Equipment official fields and cadastral sanitation queue

Use this pattern when an operational equipment base has many duplicated identifiers and Ryan asks to apply suggested database/data-quality improvements, not only display the current spreadsheet.

## Presentation fields vs raw source fields

Keep raw imported/source fields for audit, but expose calculated operational fields in the API/UI so the main table is readable.

Recommended calculated fields:

```text
codigo_atual = codigo_operacional > codigo_principal > bem > chave_ativo
codigo_atual_fonte = which source supplied codigo_atual
tag_operacional = tag_sugerida > tag atual
modelo_informado = raw modelo from the source
modelo_comercial = trusted catalog model when known
modelo_descricao = researched/catalog description or validation note
modelo_fonte = catalog source / internal-code / pending-validation marker
modelo_confianca = alta | media | baixa | sem_modelo
saneamento_prioridade = ordered issue list for cleanup triage
```

Do not remove raw fields (`chave_ativo`, `codigo_principal`, `codigo_operacional`, `bem`, `tag`, `placa`, etc.) from detail/audit views unless Ryan explicitly asks. The main/base-consolidada screen can hide or de-emphasize them in favor of the calculated fields.

## Model catalog behavior

For known commercial models, return a concise operational description plus a high-confidence commercial label.

For internal/code-like models such as `DIF1001`, `OUT1001`, `EQA1001`, return an explicit internal/non-searchable validation message. Do not fabricate a researched manufacturer/model.

For unknown but plausible models, return a validation message with context from `marca`, `equipamento`, and `tipo`, and mark confidence as `media` or pending validation.

## Saneamento priority queue

A useful initial ordering for cadastral cleanup:

```text
1_equipamento_vazio
2_placa_igual_codigo_ou_chave
3_modelo_interno_ou_vazio
4_tag_vazia_ou_incorreta
5_tipo_vazio
6_marca_vazia
```

Expose this queue in the API and add quick filters for high-volume cleanup classes such as model internal/vazio, tipo vazio, and marca vazia.

## Verification pattern

Before claiming success, verify all three levels:

1. Automated suite/build, for example `./scripts/test-all.sh`.
2. HTTP route checks:
   - active routes return `200`;
   - removed modules return `404`;
   - stale API endpoints return `404`.
3. API sample check for one known equipment confirming calculated fields exist and have expected values.

Example assertions to print/check:

```text
codigo_atual=<value>
codigo_atual_fonte=<source>
tag_operacional=<tag>
modelo_informado=<raw>
modelo_comercial=<trusted or null>
modelo_descricao=<description or validation note>
modelo_fonte=<source marker>
modelo_confianca=<confidence>
saneamento_prioridade=[...]
```

If a remote URL was part of the request, verify the remote separately after deploy. If the remote cannot be reached, say the local project is validated but the remote was not changed; do not imply production/server success.
