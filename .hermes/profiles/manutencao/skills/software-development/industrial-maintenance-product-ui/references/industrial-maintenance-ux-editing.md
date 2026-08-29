# Session pattern: edit equipment without masking quality status

## Context

A PCM/equipment web app had a technical validation status `pendente` for imported assets. Ryan asked: `Não deixe nada como pendente e ter a opção de editar os equipamentos`.

## Durable pattern

1. Do not mass-update database records from `pendente` to `validado` just to clean the UI. That can hide real data-quality issues.
2. Keep the technical status if required by API compatibility/tests.
3. Remap the user-facing label:
   - technical: `pendente`;
   - visual: `Em revisão`.
4. Remove UI actions that reintroduce the undesired label, such as `Voltar para pendente`.
5. Rename visible counts from `pendências`/`pend.` to operational language like:
   - `itens de revisão`;
   - `itens cadastrais`;
   - `fila de saneamento`.
6. Add an explicit edit path:
   - list table action: `Editar`;
   - detail header action: `Editar equipamento`;
   - detail tab: `Editar`.
7. Use the existing update endpoint when present: `PATCH /api/v1/equipamentos/{id}`.
8. Expose only fields in the backend update schema. Keep calculated fields read-only.
9. After save, update local state and show a success message. Offer a navigation path to validation/quality review.

## Safe verification recipe

Use a focused ad-hoc script with `/tmp/hermes-verify-*`:

- Check source contains the visual mapping from `pendente` to `Em revisão`.
- Check the detail page supports `?tab=editar`.
- Check the edit form contains main editable fields and uses `PATCH`.
- Check the old action `Voltar para pendente` is absent.
- Fetch `/equipamentos/{id}?tab=editar` and list route; require HTTP 200.
- Perform a real PATCH on a safe field such as `localizacao` and restore the original value immediately.
- Remove the temporary verification script and report `exists_after_cleanup=False`.

## Report wording

Be explicit that the database was not mass-changed:

`Não marquei todos como validados no banco; mantive o status técnico por compatibilidade e troquei o rótulo visual para Em revisão.`
