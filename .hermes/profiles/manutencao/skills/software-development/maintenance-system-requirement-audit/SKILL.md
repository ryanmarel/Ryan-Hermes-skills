---
name: maintenance-system-requirement-audit
description: Use when auditing maintenance delivery against live data.
version: 1.0.0
---

# Maintenance System Requirement Audit

## When to use

Use when Ryan asks whether a maintenance/PCM implementation, phase, prompt, or roadmap is actually complete. This is an evidence audit, not a recap of prior work.

## Core rule

Do not mark a requirement complete because a route exists, a screen renders, a summary says it was delivered, or a test suite is green. Confirm the contract across database, API/read model, UI, and tests.

## Workflow

1. Extract requirements into a checklist grouped by phase and mark each as `concluído`, `parcial`, `pendente`, or `bloqueado`.
2. Inspect the live database: applied migration version; relevant tables/columns/foreign keys; and real counts grouped by the values in question.
3. Call the exact APIs used by the UI with real filters and compare returned totals/fields to database facts.
4. Inspect frontend route/component wiring: navigation, query parameters, server-side pagination/filtering, and shared master detail.
5. Review focused tests for the requirement, then run the full relevant suite plus frontend lint/build.
6. Report gaps in priority order: data-contract correctness, destructive-data risk, workflow correctness, then visual/QA issues.

## Persisted versus computed fields

A common regression is a response schema exposing a computed legacy value with the same semantic name as a new persisted column. This can make a database migration look complete while filters, cards and counts are wrong.

For every migrated classification field (such as `modalidade_posse`):

- query database counts for every supported state;
- query API filters for every supported state;
- compare totals exactly;
- inspect serializer/schema properties for computed-field shadowing;
- verify UI views use the persisted contract rather than a heuristic.

Do not declare a view such as CBM, Alugados or EMS complete until both positive and negative filter states return real expected records.

## Import verification

For incremental spreadsheet imports, require evidence for:

- preview causes no write;
- confirm rejects altered source hash;
- a repeated confirmation/file does not create duplicates;
- missing incoming values do not erase stored values;
- absent rows do not delete existing records;
- conflicts are returned for review and never merged automatically;
- history records file, hash, counters and origin.

## Output format

Keep the final answer concise but auditable:

```text
Conclusão: parcial|concluído|bloqueado.

Concluído:
- ... evidence

Pendências:
1. ... observed DB/API/UI mismatch and impact

Validação:
- backend: ...
- frontend: ...
- QA visual: ...

Próxima prioridade: ...
```

## Pitfalls

- Do not treat HTTP 200 as semantic correctness.
- Do not trust a frontend filter if it requests `limit=5000` and filters locally.
- Do not infer a migration succeeded from the presence of a table alone; verify data and API behavior.
- Do not report inferred/estimated operational counts as real indicators.
