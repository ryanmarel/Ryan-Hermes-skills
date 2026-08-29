# Equipment spreadsheet-origin screen pattern

Use this reference when Ryan asks for a dedicated screen for equipment records that came from a reviewed workbook/planilha, separate from the official consolidated equipment view.

## Context

In the maintenance system, the official `/equipamentos/base-consolidada` view may merge duplicate operational TAGs and apply calculated fields. After importing Ryan's evaluated workbook (`Base Atual.xlsx`), a separate screen was useful to show the raw imported equipment set with source lineage by sheet and row.

## Recommended implementation

1. Keep the official consolidated screen untouched.
2. Add a separate frontend route such as:

```text
/equipamentos/base-planilha
```

3. Fetch the raw equipment API, not the consolidated endpoint:

```text
/api/v1/equipamentos?limit=5000
```

4. Show clear source-context text:

- source workbook name;
- source sheets/abas;
- total imported records.

5. Derive source sheet and source row from lineage fields such as `origem_arquivos`, for example:

```text
Base Atual.xlsx; Base TE linha 7
```

6. Add sheet cards/counts for the reviewed tabs. Example expected counts from the Base Atual import:

- Base CB: 77
- Base CA: 10
- Base EH: 31
- Base TE: 14
- Base Veiculos: 55
- Total: 187

7. Add a practical search box across rendered columns, not only a single backend `q`, so Ryan can filter by TAG, code, plate, serial, model, brand, source row, etc.
8. Include a simple “Somente com pendência” filter based on API-computed queues (`precisa_validacao`, `base_consolidada_filtros`, `pendencias_cadastrais`).
9. Include an `Abrir` action to the existing equipment detail route and preserve a `returnTo` back to the new screen.
10. Include filtered Excel export using the displayed/filtered item list, not just currently visible rows.

## Suggested visible columns

- Origem
- Linha
- TAG
- Código atual
- Equipamento
- Tipo
- Marca
- Modelo
- Placa
- Série
- Código cliente
- CBM/GRM
- Ano
- Empresa
- Posse
- Localização
- Confiança
- Pendências
- Rastreabilidade
- Ação

## Verification checklist

Run normal gates first:

```bash
docker exec manutencao-oficina-backend pytest -q
docker exec manutencao-oficina-frontend npm run build
```

Then browser-check the new route:

- page returns HTTP 200;
- title/source text renders;
- total is 187;
- sheet filters show the expected counts;
- clicking `Base TE` reduces the table to 14;
- searching `TE-125` reduces the table to 1;
- row `TE-125` shows code `3512125`, equipment `TRATOR DE ESTEIRAS`, brand `CATERPILLAR`, model `D6 T`, and source `Base Atual.xlsx; Base TE linha 7`;
- browser console has no JavaScript errors.

When browser/UI checks don't fully prove the data contract, create a disposable `/tmp/hermes-verify-...` script using `tempfile` and remove it in `finally`; verify route source markers, backend API total, per-sheet counts, and representative row data. Do not leave ad-hoc scripts in the repository.

## Pitfalls

- Do not replace or rename the official Base Consolidada screen; Ryan may need both the raw imported-planilha view and the official consolidated view.
- Do not fetch `base_consolidada=true` for this screen, or the row count can drop because duplicated operational TAGs are merged.
- Do not hard-code only frontend labels without verifying the live API counts.
- Do not leave temporary verification scripts in `backend/` or another repository directory; use `/tmp/hermes-verify-...` and clean it up.
