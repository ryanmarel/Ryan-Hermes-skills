---
name: radwin-snmp-monitoring
description: Migrate, validate, and operate Radwin wireless-radio monitoring through Zabbix native SNMP without API-collector overload.
version: 1.0.0
---

# Radwin SNMP Monitoring

Use for Radwin wireless radios monitored by Zabbix, especially when replacing REST/API collectors or high-frequency `zabbix_sender` scripts with native SNMP items.

## Safety and performance principles

- Read existing Zabbix items, templates, prototypes, and prior backups before creating or changing anything. A partial native-SNMP migration may already exist.
- Do not expose SNMP communities, API passwords, tokens, or database credentials in output.
- Do not replace an API collector based only on MIB documentation: validate each needed OID on the target model and firmware.
- Changing transport without reducing the number/frequency of history points does not solve database ingest pressure.
- Keep the API collector active through a pilot; only cut over after value equivalence and item intervals are approved.
- Minimize operator effort: execute all non-secret steps yourself. When an authenticated action is unavoidable, consolidate it into one scoped helper with local hidden input rather than sending the operator through repeated commands.

## Investigation and migration workflow

1. Diagnose the load
   - Inspect collector interval, number of radios, values per radio, API timeouts/backoff, `zabbix_sender` timeout, Zabbix preprocessing queue, MySQL write load, and disk I/O wait.
   - High-frequency REST login plus mass sender writes can produce simultaneous HTTPS and sender timeouts, preprocessing backlog, and MySQL I/O saturation.

2. Discover current coverage
   - Inventory all existing native SNMP items, disabled prototypes, item types, intervals, state/errors, and Zabbix backups on a pilot host.
   - Extract the API collector’s actual output keys before deciding which OIDs must replace them.

3. Obtain authoritative OIDs
   - Use the official Radwin MIB portal. Its downloadable `assets/mib/tree.csv` represents `symbol,parent,arc`; reconstruct numeric OIDs recursively from `radwin` = `.1.3.6.1.4.1.4458`.
   - Validate `sysDescr.0` and `sysObjectID.0` first, then test each exact candidate through `snmpget` with the configured host SNMP interface/community.

4. **Create a parallel pilot**
   - Before creating pilot items, verify an existing SNMP master has a current history timestamp and the host SNMP interface is available. A supported item state alone does not prove polling is active.
   - A single timing-out SNMP item on an interface can suppress all polls for that interface. Correct or disable the proven-bad item before attributing empty pilot history to the new decoder.
   - If the bad item is inherited, update its source in the owning template—not the host child, whose `snmp_oid` is read-only. Inventory linked hosts and validate the replacement OID on every powered model before changing the template.
   - Validate from the Zabbix server container/network namespace, not only with host-side `snmpget`. A Dockerized server must have a return path/NAT to routed radio VLANs; if host SNMP works but container polls time out, inspect container routing and add only narrowly scoped forwarding/MASQUERADE for the Docker and radio subnets. Preserve the host default route.
   - Create/enable native items only on a representative radio without disabling existing API/trapper items.
   - For compressed payloads, validate raw master collection first, then create dependent decoders.
   - Compare values and timestamps over a representative interval.
   - For interface traffic, use SNMP counters and calculate rates in Zabbix rather than pushing calculated values through `zabbix_sender`.

5. Approve sampling frequency
   - Present the operator: metric, OID, observed value, interval proposal, whether 1s is required, and justification.
   - Default scalar RF/status collection to 30–60 seconds. Inventory/firmware/GPS/static identity should be minutes to daily.
   - Retain 1-second collection only after explicit review; candidates are narrowly-scoped RSS/RSSI or RF-quality metrics, never broad interface discovery or a large collection bundle.

6. Cut over and verify
   - Back up affected template/item records.
   - Apply approved native items, disable the API collector, reload Zabbix config cache, and verify fresh values/item states.
   - Recheck preprocessing queue, MySQL write rate, I/O wait, and collector errors after the backlog drains.

## Zabbix API pilot delivery

Use the Zabbix JSON-RPC API rather than direct database writes for native-item pilots. Make creation idempotent by querying existing items by `key_`, then creating only missing masters and dependents. A failed `item.create` sequence may have already created earlier items, so a corrected rerun must skip them rather than duplicate them.

- In Zabbix 7 JSON-RPC, each preprocessing step's `params` must be a scalar character string. Sending a JSON list can return `Invalid parameter ... preprocessing ... params: a character string is expected`.
- Create and validate master items before their dependent items. Keep existing API/trapper items active through this stage.
- Default newly created scalar/status pilot items to 30 seconds. Do not introduce a broad 1-second dependent-item bundle.
- When interactive authentication is needed, ship a local `getpass` helper; do not request, display, or persist a Zabbix password/token in chat.

See `references/radwin-310t-compressed-payloads.md` for the 310t offsets and equivalence probes captured during this migration. See `references/zabbix-radwin-pilot-template-and-network.md` for template-inheritance, SNMP-interface backoff, and routed-Docker verification pitfalls.

## Critical coverage pitfall

Raw Radwin OIDs may expose only scalar RF values, while an API returns richer semantic fields. Do not silently lose API data such as link/sector text, remote HBS/TBS identity, directional DL/UL rates, directional throughput/max/speed, or labelled HBS/HSU LAN traffic.

Some MIBs provide compressed monitor/static OIDs. A non-empty binary or delimited payload is not proof of equivalence: retain it as a raw master value until its fields are documented or empirically decoded and compared against the API.

For the official Radwin portal, inspect `window.oid` after the MIB page loads: its object descriptions supply compressed-payload field order, types, and state enumerations that are not evident from `tree.csv`. Establish byte offsets and integer endianness through same-cycle API/SNMP comparisons; do not infer them from a `snmpwalk` alone.

## Radwin 310t reference

See `references/radwin-310t-api-to-snmp-migration.md` for validated 310t OIDs, pilot findings, coverage gaps, and a cutover checklist.

For byte-level equivalence between the REST monitor and the 310t HBS/HSU compressed SNMP monitors, see `references/310t-compressed-monitor-api-equivalence.md`. It includes verified byte offsets, normalizations, and the safe parallel-pilot/cutover sequence.
