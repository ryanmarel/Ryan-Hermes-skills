# Base Consolidada table column refinement

Use this reference when Ryan iterates on the Base Consolidada table columns in the maintenance system.

## Pattern learned

Ryan may ask for several small visual/system changes in sequence:

- remove audit/noisy columns from `/equipamentos/base-consolidada`;
- remove the matching filter controls automatically;
- reorder operational fields with an exact leading order;
- keep the rest in a sensible operational order.

Treat these as system/UI changes, not only spreadsheet/export changes.

## Preferred implementation

1. Locate the single table column contract, usually a `columns` array in the screen component.
2. Remove unwanted columns from that array, not from individual header/body/filter blocks, when the table/filter/export are generated from the array.
3. For Ryan's preferred Base Consolidada leading order, use:
   1. `ID`
   2. `TAG`
   3. `Código atual`
   4. `Equipamento`
   5. `CBM/GRM`
   6. `Placa`
   7. `Frota`
   8. `Código cliente`
4. Put remaining fields in practical lookup order, for example:
   - `Série`, `Asset ID`, `Marca`, `Tipo`, `Fonte tipo`;
   - model/research fields;
   - `Ano`, `Empresa`, `Posse`, `Localização`;
   - descriptive/origin fields such as `Descrição original`, `Regra TAG`, `Origem arquivos`.
5. Keep `Ação` last if it is rendered outside the column array.

## Verification

Run normal frontend checks:

```bash
docker compose exec -T frontend npm run lint -- --no-cache
docker compose exec -T frontend npm run build
```

Then verify the live route:

- open `/equipamentos/base-consolidada`;
- inspect rendered first-row table headers in the DOM;
- confirm removed labels are absent from both header and filter row;
- confirm the first 8 headers match Ryan's requested order exactly.

For focused regression confidence, a temporary script under `/tmp/hermes-verify-*.py` can assert:

- source `columns` order;
- removed labels/keys absent;
- live route HTTP 200;
- served shell or DOM check contains no removed labels.

Delete the temporary script after execution. Do not leave one-off verification scripts in the repo unless they become reusable tests.
