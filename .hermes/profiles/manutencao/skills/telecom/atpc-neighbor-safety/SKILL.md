---
name: atpc-neighbor-safety
version: 1.0.0
author: Hermes Agent
license: MIT
description: "Use for safe ATPC neighbor decisions."
metadata:
  hermes:
    tags: [atpc, tbs, tmu, rssi, gnss, neighbors, capacity, dry-run]
    related_skills: [radwin-snmp-monitoring, remote-docker-webapp-maintenance]
---

# ATPC Neighbor Safety

## When to Use

Use when designing, auditing, or evolving ATPC decisions involving multiple TBS neighbors, RSSI limits, GNSS evidence, traffic capacity, handover, or TX-power changes.

## Operating model

The system must work with the current reality first. Manual neighbor relations are valid baseline input. GNSS from all machines is an optional future precision improvement, not a prerequisite. Combine manual relations with measured transitions, TBS coordinates, available GNSS, RSSI, modulation, throughput, loss, and radio health.

Keep these sources distinct:

- `manual`: relation entered by engineering/operator.
- `measured`: relation observed in historical association transitions.
- `geographic`: candidate suggested by TBS coordinates and sector geometry.
- `validated`: candidate passing geography, history, radio quality, capacity, and stability checks.
- `estimated` or missing: never silently promote to validated.

## Safe decision order

1. Persist multiple candidate neighbors per source TBS with explicit priority.
2. Expose alert, protection, critical, rolling-window, and consolidation values in the frontend; persist them in settings and validate alert < protection < critical.
3. Alert early when source throughput reaches the configured threshold (default 50 Mbps).
4. Protect the source at the configured protection threshold (default 55 Mbps) and treat the configured critical threshold (default 60 Mbps) as critical.
5. Keep operational mode selectable in the frontend but require explicit confirmation before `dry_run_mode=false`; never force DRY-RUN back on restart after an explicitly confirmed activation.
4. Never reduce source TX while it is the only safe coverage path for a weak-RSSI terminal.
5. Evaluate neighbors sequentially. Skip a candidate without fresh capacity, acceptable RSSI, stable modulation, or healthy radio state.
6. If a neighbor is near its capacity protection limit, continue to the next candidate.
7. Precondition the selected target before reducing the source.
8. Keep DRY-RUN until real write safety, range, rollback, and operator approval are established.

## Fast consolidation

With a 30-second collector, use a short rolling window:

The default fast policy is 6 consecutive samples in about 3 minutes, or 6 of 8 samples within at most 4 minutes when one sample may be missing. The frontend may configure the consolidation duration and sample count within validated safe bounds.

A candidate handover is not consolidated by RSSI alone. Require repeated association evidence, RSSI within range, no critical loss/UAS, stable modulation, and target capacity below protection. A fast 3–4 minute gate can trigger a decision; continue background observation for rollback and degradation detection.

## Effectiveness validation

Record before, stabilization, and after windows:

- source and target TBS association;
- RSSI median and low percentile;
- throughput and capacity of both bases;
- modulation/rate;
- loss, latency, UAS, and radio health;
- number of handovers and return/oscillation events;
- telemetry continuity.

Classify the result:

- `success`: target assumed the terminal, source load fell, target stayed safe, and quality did not degrade.
- `partial`: RSSI improved but association or source-load relief did not occur.
- `failed`: quality degraded, target overloaded, association oscillated, or telemetry was interrupted.
- `hold`: evidence or capacity is insufficient.

## TBS physical registry

Maintain a persistent TBS registry separate from neighbor edges. Store TBS name/IP, latitude, longitude, azimuth, tilt, sector width, height, source, discovery status, and update time. Coordinates may be populated from verified Zabbix GPS items when they exist; never infer azimuth or tilt from distance. Keep missing engineering fields visibly pending.

When the inventory displays bases as `TW-01`, `TW-02`, etc. while Zabbix/capacity uses technical identifiers such as `TBS_TW_01`, bind the UI selects to the technical identifier and show the inventory label only as presentation. Build the catalog from the local registered inventory, persisted capacity, registered sites, and active Zabbix hosts containing both GNSS OIDs. Keep measured transition history in a dedicated `Transições TBS` tab with bounded scrolling; it is reference evidence and must not be mixed into manual configuration controls.

## GNSS and map evidence

Historical coverage is observed RF evidence, not a theoretical propagation guarantee. Use TBS positions, azimuth/sector geometry, terminal GNSS tracks where available, connected-TBS transitions, and RSSI history to rank candidates. If only one terminal has GNSS, use it without pretending all terminals are covered by the same evidence.

## Safety invariants

- Never issue SNMP SET from collection or recommendation code.
- Do not select a target with unknown capacity.
- Do not lower the source before target validation.
- Do not make a decision from one sample.
- Do not allow repeated identical DRY-RUN decisions to masquerade as applied progress; persist plan state or cooldown evidence.
- Preserve a rollback plan and timestamped backups before code/schema changes.
- Redact communities, passwords, tokens, and private keys from logs and reports.

## Frontend configuration layout

Keep manual topology, physical TBS geometry, and measured transition evidence as separate sections. Manual neighbor and site forms must use selects backed by the registered technical TBS catalog; do not allow free-form TBS identifiers. The physical registry may accept manual latitude/longitude and should provide an authenticated read-only discovery action for verified Zabbix OIDs (`radwin.Lat`/`radwin.Long`). Store horizontal and vertical sector opening separately. Keep measured transition history in its own bounded scroll region outside the manual configuration controls.

Expose capacity alert/protection/critical thresholds, rolling window, consolidation duration, and sample count in the frontend. Persist them in settings and validate their ordering/ranges server-side. The operational mode selector may expose real mode, but active SNMP writes require explicit confirmation and the current server mode must remain unchanged unless the operator confirms.


- [ ] Manual and measured neighbors are distinct.
- [ ] More than one neighbor can be stored per source.
- [ ] Capacity alert/protection/critical thresholds are explicit.
- [ ] Rolling-window sample count and maximum decision time are visible.
- [ ] Candidate selection skips overloaded or unknown targets.
- [ ] TBS coordinate/azimuth/tilt data records provenance.
- [ ] Map overlays use historical evidence without overstating certainty.
- [ ] Fast consolidation checks association, RSSI, quality, and capacity.
- [ ] Effectiveness and rollback are recorded.
- [ ] DRY-RUN remains enabled until explicitly approved otherwise.
- [ ] Tests cover alert threshold, candidate fallback, missing capacity, persistence, and no-write behavior.

## Reporting

Report exact thresholds, sample windows, source/target evidence, capacity state, proposed action, whether a write occurred, and any missing data. Say `HOLD` when the evidence is insufficient; never fill gaps with guessed topology or coordinates.