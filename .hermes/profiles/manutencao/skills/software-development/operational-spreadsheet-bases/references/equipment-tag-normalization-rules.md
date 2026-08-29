# Equipment TAG normalization rules from Base Consolidada sessions

Use this reference with the `operational-spreadsheet-bases` skill when Ryan asks to correct equipment TAG logic or merge duplicated equipment rows in the Base Consolidada.

## Context

Ryan corrected the official operational TAG logic during Base Consolidada cleanup. The key lesson is to convert validated examples into reusable tag-generation rules and regression checks, not to patch only the visible row.

## Rules validated by Ryan

### Caminhão pipa / irrigador

Official sigla: `CP`.

Use `CP` for these type labels and close variants:

```text
CAMINHAO PIPA
CAMINHÃO PIPA
CAMINHAO PIPA IRRIGADOR
CAMINHÃO PIPA IRRIGADOR
```

Do not generate `CPI` from the three initials of `CAMINHAO PIPA IRRIGADOR`.

Validated examples:

```text
4513087 -> CP-087
4513091 -> CP-091
4123524 -> CP-524
CBM551 / Z148551 -> CP-551
CBM553 / Z148553 -> CP-553
```

Implementation pattern:

1. Add explicit known-type mappings before fallback initial generation.
2. Keep number extraction from long codes as last three digits where appropriate.
3. Verify the old wrong form such as `CPI-087` no longer appears in the consolidated API.

### Special corrected equipment type siglas

Ryan validated these specific replacements:

```text
CARRETA BAU OFICINA MOVEL / 4191001 -> BF-001, not CBO-001
CAMINHAO TANQUE ABAS / Z148404 -> CT-404, not CTA-404
```

Implementation pattern: add explicit type mappings before fallback initial generation:

```text
CARRETA BAU OFICINA MOVEL -> BF
CAMINHAO TANQUE ABAS -> CT
CAMINHAO TANQUE -> CT
```

### Motobomba

Official sigla: `MB`.

Ryan validated that `MOTOBOMBA` uses `MB` plus the last two digits of the operational code.

Examples from the Base Consolidada:

```text
Z1482001 -> MB-01
Z1482002 -> MB-02
Z1482005 -> MB-05
Z1482031 -> MB-31
```

Do not generate fallback tags like `MOT-001`; always use `MB-NN` for motobomba.

### Internal compact machine codes

Ryan validated that internal compact machine codes can represent the same physical equipment as the official operational TAG.

Examples:

```text
MEH35002 -> EH-02
MTE18002 -> TE-02
```

General pattern:

```text
M + <operational sigla> + <internal number ending in NN> -> <operational sigla>-NN
```

Apply this only after the equipment type/context supplies the operational sigla, e.g. `ESCAVADEIRA HIDRAULICA -> EH`, `TRATOR DE ESTEIRAS -> TE`.

## Merge behavior

After tag normalization, the Base Consolidada should merge duplicate rows under the corrected official TAG. Keep the source rows/raw database records intact for audit unless Ryan explicitly asks for physical cleanup.

Audit note should include markers like:

```text
tag_consolidada=CP-087
registros_unidos=2
ids_unidos=...
chaves_unidas=4513087, 4513087CAMINHAOPIPAIRRIGADOR
```

For compact machine codes:

```text
tag_consolidada=EH-02
chaves_unidas=MEH35002, MEH35002ESCAVADEIRAHIDRAULICANT
```

## Verification checklist

- Unit-test the tag builder for the Ryan-provided examples.
- API-test Base Consolidada to assert no duplicate operational TAGs.
- API-test representative merged tags and audit markers.
- Live API ad-hoc check should print total rows, filled TAGs, duplicate count, and sample corrected tags.
- Browser-filter at least one corrected TAG, e.g. `f_tag_unificada=CP-087`, and check there is exactly one displayed row and no new JS errors.
