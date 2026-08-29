# Manutenção Oficina — Base Atual.xlsx refresh

This reference captures the validated live-source pattern for Ryan's Manutenção Oficina project.

## Live workbook

Windows path:

```text
C:\Users\JM\OneDrive - Construtora Barbosa Mello SA\Área de Trabalho\Sis. Manutenção\Base Atual.xlsx
```

WSL path:

```text
/mnt/c/Users/JM/OneDrive - Construtora Barbosa Mello SA/Área de Trabalho/Sis. Manutenção/Base Atual.xlsx
```

## Sheet rule

Exclude the first sheet:

```text
Base
```

Use only:

```text
Base CB
Base CA
Base EH
Base TE
Planilha1
Base Veiculos
Base UTM
```

Ryan corrected the workflow: these validated tabs are already used in the system and can update the operational base directly.

## Observed import shape

Last observed row counts:

```text
Base CB        77
Base CA        10
Base EH        31
Base TE        14
Planilha1      13
Base Veiculos  55
Base UTM       12
```

Raw rows: `212`.
Unique equipment records after TAG/chave merge: `196`.
Duplicate TAG/chave groups observed: `16`.

## Header variants to map

- TAG: `TAG`, `TAG CBM`
- Protheus: `Codigo Protheus`, `Protheus`
- GRM: `TAG GRM`, `Codigo GRM`, `codigo GRM`, `GRM`, `CBM/GRM`
- DB/client code: `Código DB`, `Código cliente`
- Description/type: `Descrição`, `Tipo`, `Descrição original`, `OBS`
- Model: prefer `Modelo comercial`, fallback `Modelo informado`
- Source should be recorded as `Base Atual.xlsx; <sheet> linha <n>`.

## Required validation

After refresh, verify:

```text
SELECT count(*) FROM equipamentos; -- expect 196 unless Ryan changes scope
```

Also verify all rows use Base Atual and none use only the excluded `Base` sheet.

The UI smoke test should confirm `/equipamentos/base-planilha` shows `196 equipamentos encontrados` and cards such as `CA-01` / `CA-02`.

## Pitfall

OneDrive may change file size/hash during a session. Recompute SHA256 immediately before import and report the hash actually used, not only the first analysis hash.
