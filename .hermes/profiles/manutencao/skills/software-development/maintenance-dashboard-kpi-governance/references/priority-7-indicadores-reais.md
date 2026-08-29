# Priority 7 — indicadores reais

## Context

In the maintenance-office system, the user explicitly required that dashboard KPIs must not be fabricated while the underlying operational sources are incomplete.

The current safe dashboard scope is cadastral/data-quality indicators only. Maintenance performance KPIs must stay blocked until their required source tables are populated and validated.

## Required KPI gates

- Disponibilidade: requires OS, downtime/stop events, and an operational calendar.
- MTBF/MTTR: require failure events and service-order time intervals.
- Custo: requires material, purchasing, and appropriation/cost allocation records.
- Aderência preventiva: requires preventive scheduling and execution records.
- Backlog horas: requires estimated hours per backlog item.

## API pattern used

The dashboard payload added `indicadores_manutencao` with null values and explicit reasons:

```text
disponibilidade None sem_dados_suficientes Precisa OS/paradas/calendário.
mtbf None sem_dados_suficientes Precisa falhas e tempos de OS.
mttr None sem_dados_suficientes Precisa falhas e tempos de OS.
custo None sem_dados_suficientes Precisa material/compra/apropriação.
aderencia_preventiva None sem_dados_suficientes Precisa programação + execução.
backlog_horas None sem_dados_suficientes Precisa horas estimadas.
```

Metadata policy:

```text
Não liberar KPI operacional sem dados reais suficientes.
```

## Frontend pattern used

The dashboard displayed:

- `Indicadores reais • sem KPI falso` in the hero badge.
- A clear top badge: `Manutenção real: sem dados suficientes`.
- Real cadastral/quality metric cards first.
- A separate `KPIs operacionais de manutenção` section where each KPI shows:
  - `Sem dados`;
  - `Bloqueado`;
  - a direct reason;
  - required source list.

## Tests that protected the behavior

Add backend tests that assert:

- dashboard summary still returns real equipment/quality counts;
- operational KPI keys exist;
- each operational KPI has `valor is None`;
- each has `status == sem_dados_suficientes`;
- each has the exact required-source reason;
- the metadata policy is present.

Browser QA should assert visible text such as:

```text
Indicadores reais • sem KPI falso
Manutenção real: sem dados suficientes
Disponibilidade
Precisa OS/paradas/calendário
```
