---
name: maintenance-dashboard-kpi-governance
description: Use when gating maintenance dashboard KPIs on real data.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [maintenance, pcm, dashboard, kpi, data-quality, operational-data]
---

# Maintenance Dashboard KPI Governance

## When to Use

Use when creating, reviewing, or refactoring dashboards for maintenance, PCM, workshop operations, equipment management, preventive maintenance, backlog, horimeters, costs, MTBF/MTTR, availability, or operational KPIs.

## Core rule

Do not create fake operational indicators. If the required real source data is missing, the dashboard must say `sem dados suficientes` instead of showing zeroes, sample values, guessed percentages, inferred costs, or placeholder KPIs that look real.

## KPI release gates

Only release each KPI when the required source data exists and is validated:

| KPI | Required real data before release |
| --- | --- |
| Disponibilidade | OS/paradas/calendário operacional |
| MTBF | Falhas + tempos de OS |
| MTTR | Falhas + tempos de OS |
| Custo | Material + compra + apropriação |
| Aderência preventiva | Programação preventiva + execução preventiva |
| Backlog horas | Horas estimadas dos itens de backlog |

## Recommended API contract

When a KPI is not ready, return explicit null-state metadata:

```json
{
  "label": "Disponibilidade",
  "valor": null,
  "unidade": "%",
  "status": "sem_dados_suficientes",
  "motivo": "Precisa OS/paradas/calendário.",
  "fonte_requerida": ["ordens de serviço", "paradas", "calendário operacional"]
}
```

Use a grouped object such as `indicadores_manutencao` and add a metadata policy like:

```text
Não liberar KPI operacional sem dados reais suficientes.
```

## What the dashboard may show before operational data exists

Safe indicators before OS/failure/cost/estimated-hour data exists:

- total of official equipment records;
- active/in-scope equipment from the official base;
- registration/data-quality exceptions;
- missing TAG/location/plate/identity fields;
- counts of imported/staged records where the source file is real;
- read-only operational-source readiness indicators, clearly labeled as readiness/quality, not performance.

## UI pattern

1. Separate `Indicadores cadastrais/qualidade` from `KPIs operacionais de manutenção`.
2. Mark unavailable maintenance KPIs with badges such as `Bloqueado` or `Sem dados suficientes`.
3. Show the reason and required sources directly in each KPI card.
4. Use wording that prevents operational misinterpretation:
   - Good: `Sem dados`, `Precisa falhas e tempos de OS`.
   - Bad: `0%`, `0 h`, `R$ 0`, `100%`, `Estimado`, unless these are actual calculated values from validated source records.
5. Keep links to real modules already backed by source data, e.g. equipment base, controlled preventives, real backlog, read-only horimeters.

## Verification checklist

Before claiming completion:

- Backend tests assert every gated KPI has `valor is None` and `status == sem_dados_suficientes`.
- API response includes required-source reasons for each blocked KPI.
- Frontend build/lint passes.
- Browser QA confirms the dashboard visually shows operational KPIs as blocked/sem dados, not as real values.
- If a KPI becomes real later, add tests proving its source tables contain enough data before changing its status/value.

## Reference

See `references/priority-7-indicadores-reais.md` for the maintenance-office session pattern and concrete payload/examples.
