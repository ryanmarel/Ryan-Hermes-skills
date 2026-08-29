# Generated TAG audit for allowed spreadsheet sources

Use this reference when a spreadsheet-backed system imports the correct allowed rows but displays equipment under TAGs that do not exist in the allowed source sheets.

## Problem pattern

A record can pass sheet allowlist validation and still appear wrong because the read model or schema computes a display TAG from type/code rules.

In Ryan's Manutenção Oficina project, `Base Atual.xlsx` correctly imported these from allowed sheets:

```text
Base UTM: CBM-402, CBM-403, CBM-404
Base EH: EH-1051, EH-1052, EH-1053, EH-1054, EH-1055, EH-1056, EH-1058, EH-1001, EH-1002, EA-122
Base TE: TE-1153
Base UTM: CBM-302, CBM-304, CBM-305, CBM-455
```

But automatic TAG generation displayed values that were not in the allowed sheets and only matched the excluded/legacy sheet:

```text
CA-402, CA-403, CA-404
EH-051, EH-052, EH-053, EH-054, EH-055, EH-056, EH-058
EH-001, EH-002, EH-122
TE-153
CG-302, CG-304, CG-305
CM-455
```

## Correct rule

If the allowed sheet already provides a structured TAG, preserve it as the operational/display TAG. Do not replace it with a generated/reduced TAG unless Ryan has explicitly validated that normalization.

Examples of structured TAGs to preserve:

```text
EH-1051
CBM-304
TE-1153
EA-122
```

## Audit workflow

1. Build identifier/TAG sets from the live workbook immediately before the audit:
   - one set for allowed sheets;
   - one set for excluded sheets.
2. Fetch or compute each equipment row's:
   - raw/source `tag`;
   - computed `tag_sugerida`;
   - displayed `tag_operacional`.
3. Flag rows where:

```text
tag_operacional != tag
AND tag_operacional not in allowed-sheet TAGs/identifiers
```

4. If the raw/source TAG exists in the allowed sheets, preserve the raw/source TAG.
5. Verify that bad generated tags return zero results in the API/UI and good source tags remain searchable.

## Pydantic/FastAPI response-model pitfall

If computed fields live on a Pydantic response model, service-level dict overrides may be recomputed away by `response_model=...` serialization. When that happens, fix the underlying tag-generation rule or computed-field logic, not only the post-serialization read-model dict.

## Verification checklist

- `bad_present == []` for generated tags that are not in allowed sheets.
- `good_missing == []` for preserved allowed-sheet tags.
- Backend tests cover both tag rule behavior and read-model/API output.
- Frontend build/QA passes if cards/details use the operational/display TAG.
