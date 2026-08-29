# Current-base sheet exclusion and origin labeling

Use this pattern when a workbook contains an excluded summary/legacy sheet and several valid included sheets with similar names.

Example class of problem:

```text
Excluded exact sheet: Base
Allowed sheets: Base CB, Base CA, Base EH, Base TE, Planilha1, Base Veiculos, Base UTM
```

## Pitfall

A UI/API source like this is valid:

```text
Base Atual.xlsx; Base CA linha 2
```

But it can look like the excluded first sheet because it starts with `Base`. Do not use substring checks such as `"Base" in origem_arquivos` to prove leakage.

## Robust pattern

1. Parse sheets by exact name.
2. Import only sheets in an explicit allowlist.
3. Preserve full lineage for audit.
4. Derive friendly source fields for users:
   - `origem_abas`: allowed sheet names extracted from lineage.
   - `origem_primeira_aba_base`: true only for exact excluded lineage, e.g. `Base Atual.xlsx; Base linha 10`.
5. Add a read-model guard that removes records with forbidden exact-sheet lineage.
6. In cards/details/export, show `Aba usada: Base CA` as the primary label and `Origem técnica completa` as secondary audit text.
7. Add a visible notice when users are concerned about leakage:
   `Primeira aba Base bloqueada. Exibindo somente abas permitidas...`

## Cross-check for true leakage

Compare identifiers from the excluded sheet against identifiers from allowed sheets:

```python
base_only = base_keys - allowed_keys
```

Then verify no live DB/API item has any identifier in `base_only`. This separates true leakage from valid items that exist in both the excluded summary sheet and an allowed detail sheet.

## Tests to add

- Excluded exact sheet is absent from import summary counts.
- API returns expected operational total.
- `origem_primeira_aba_base` is false for every item.
- `origem_abas` never contains the excluded exact sheet.
- UI/QA confirms source labels display allowed sheet names clearly.