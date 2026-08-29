---
name: spreadsheet-source-control
description: Use when approved spreadsheet sources must be enforced.
version: 1.0.0
author: Hermes Agent
license: Internal
metadata:
  hermes:
    tags: [spreadsheet-import, source-of-truth, lineage, data-quality, operational-apps]
---

# Spreadsheet Source Control

## When to Use

Use this skill when a spreadsheet-backed operational system must import only a controlled subset of a workbook: specific sheets, ranges, rows, or statuses. This applies especially when excluded sheets have names or identifiers that overlap with approved sheets.

## Core rules

1. Treat approved sources as an explicit allowlist, not as a loose string match.
2. Treat excluded sources as exact identities, e.g. exact sheet name `Base`, not substring `Base`.
3. Preserve full lineage for audit, but expose a clearer UI-facing source label.
4. Add API/read-model guardrails so stale records from excluded sources cannot appear even if they remain in the DB.
5. Validate with both source-file analysis and live API/DB output before telling the user it is fixed.

## Implementation checklist

1. Define constants:

```python
ALLOWED_SHEETS = ['Base CB', 'Base CA', 'Base EH', ...]
EXCLUDED_SHEETS = ['Base']
```

2. In the parser/importer, skip any sheet not in `ALLOWED_SHEETS`.

3. Keep raw lineage, for example:

```text
Base Atual.xlsx; Base CA linha 2
```

4. Add machine-readable read-model fields when the UI needs to show/verify source:

```text
origem_abas: list[str]
origem_primeira_aba_base: bool
```

5. Detect excluded exact-sheet lineage with a strict pattern, not a substring:

```python
FORBIDDEN_BASE_SHEET_RE = re.compile(r'Base Atual\.xlsx; Base linha \d+', re.I)
```

6. Add a read-model safety filter:

```python
items = [item for item in items if not item['origem_primeira_aba_base']]
```

7. In UI cards/details/export, show the friendly source first:

```text
Aba usada: Base CA
Origem técnica completa: Base Atual.xlsx; Base CA linha 2
```

8. If the excluded sheet and allowed sheets share similar names, add a visible notice:

```text
Primeira aba Base bloqueada. Exibindo somente abas permitidas: ...
```

## Validation checklist

- Summary endpoint shows excluded sheets separately from used sheets.
- Excluded sheet is absent from `sheet_counts` and `included_counts`.
- Live API total matches expected operational count.
- Every API item has `origem_primeira_aba_base == false`.
- No API item has the excluded exact sheet in `origem_abas`.
- API/UI source labels show the allowed sheet names clearly.
- Full backend tests and frontend build/QA pass.

## Important pitfalls

Do not classify every source string containing `Base` as the excluded first sheet. Valid sheets may be named `Base CA`, `Base CB`, `Base EH`, etc. Use exact sheet names or exact lineage regexes.

Do not stop at source-lineage checks when the UI displays computed identifiers. A row can come from an allowed sheet but appear under a generated TAG that does not exist in the allowed source. Audit raw/source `tag` vs computed `tag_sugerida` vs displayed `tag_operacional`; if the allowed sheet already provides a structured TAG, preserve it unless the user explicitly validated a different normalization.

When FastAPI routes use a Pydantic `response_model` with computed fields, service-level dict overrides can be recomputed away during serialization. Fix the underlying computed-field/tag-generation rule or schema behavior, not only the read-model dict.

## References

- `references/current-base-sheet-exclusion-and-origin-labeling.md` — detailed pattern from a maintenance equipment base where exact sheet `Base` was excluded while allowed sheets still began with `Base`.
- `references/generated-tag-audit-for-allowed-sources.md` — audit/fix pattern for cases where allowed-sheet records display generated TAGs that only exist in excluded/legacy sheets.
