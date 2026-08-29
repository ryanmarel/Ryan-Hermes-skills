# Service-order reference adaptation for Ryan's maintenance system

Use this when Ryan provides screenshots or a live demo of another CMMS/OS system as inspiration for the maintenance/officina product.

## Reference navigation pattern

1. Navigate the live reference read-only.
2. Identify reusable UX patterns, not proprietary implementation:
   - overview/list tab;
   - dashboard tab;
   - cards vs table toggle;
   - global search;
   - quick filters;
   - chart panels;
   - pagination;
   - OS/equipment detail with collapsible sections;
   - checklist/resources/acompanhamento blocks.
3. Open one representative detail record only to understand structure. Do not submit, confirm, delete, upload, or edit anything in the external demo.
4. Document the patterns as inspiration and explicitly state what will not be copied: brand, wording, layout identity, proprietary data, credentials/tokens.

## Adaptation rule for Ryan's system

Translate each visual/function pattern into the current real data contract. Do not create fake OS/cost/priority/checklist metrics just because they exist in the reference system.

Example mapping from a CMMS OS demo to a spreadsheet-backed Preventivas module:

| Reference pattern | Safe Ryan adaptation |
|---|---|
| Dashboard charts by OS situation | Chart by calculated preventive status from `horas_dias_restantes` |
| OS overview cards | Preventiva cards from CSV rows |
| OS table | Preventiva carteira table with original CSV lineage |
| Quick status filters | `status=atrasada/programada/vence_hoje/sem_referencia` |
| Service/detail sections | Read-only future detail sections: dados do serviço, programação, checklist placeholder, acompanhamento/origem |
| Export/grid functions | Client export of filtered API rows |
| Costs/priorities | Only implement if real source columns exist; otherwise defer |
| Attachments/checklist execution | Defer until a write model/storage contract exists |

## Implementation pattern that worked

For a planned module whose former DB table was removed/deferred but a real CSV exists:

1. Add failing backend tests for the new API contract first:
   - `filtered_summary`;
   - `filter_options`;
   - `charts`;
   - new filter params such as `servico`;
   - deterministic sort such as `restante_asc`.
2. Extend the read-only CSV API rather than recreating a dropped table.
3. Return both whole-source `summary` and `filtered_summary` so charts/cards can distinguish source overview from current filter result.
4. Add frontend controls using real options from `filter_options`, not hard-coded guesses.
5. For simple bar charts, an accessible HTML/CSS bar list is enough; no chart library is required for MVP.
6. Add a cards/table toggle when the reference UI has both overview cards and dashboard tables.
7. Export the filtered dataset, not just the visible page.
8. Verify with:
   - focused API tests;
   - full backend tests;
   - frontend lint/build;
   - live API probes for filter/sort/search;
   - browser QA for page, search/filter result, console errors;
   - temporary `/tmp/hermes-verify-*` script removed after execution.

## Pitfalls

- The API summary keys may differ from status keys (`programadas` vs `programada`, `atrasadas` vs `atrasada`). Build chart dictionaries explicitly instead of blindly looping status keys.
- Clicking chart/filter controls in the browser may not visibly update if the app only stages state until the `Aplicar` button is used. Verify the intended interaction model rather than assuming a click means filtering occurred.
- Static HTML checks in Next.js App Router may not contain client-rendered table/chart text. Pair source checks with live browser snapshots/API probes.
