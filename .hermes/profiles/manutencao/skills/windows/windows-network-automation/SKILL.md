---
name: windows-network-automation
description: Use when automating Windows NICs, VLANs, IPs, and routes.
version: 1.0.0
---

# Windows Network Automation

Use this skill for safe, idempotent PowerShell automation of Windows physical adapters, Hyper-V management-OS virtual NICs, VLAN tagging, static addressing, interface metrics, and route-table changes.

## Operating principles

- Inventory before mutation: adapter identity, descriptions, indexes, bindings, IP configuration, routes, Hyper-V feature/module state, and virtual-switch topology.
- Match hardware conservatively. If a descriptive match returns multiple candidates, stop instead of guessing.
- Scope every mutation to exact adapter aliases or interface indexes. Never broadly rewrite all adapters.
- Preserve unrelated management and Internet interfaces unless the user explicitly includes them in scope.
- Treat external-switch creation, NIC rebinding, default-route changes, and DHCP removal as potentially disruptive.
- Make scripts idempotent: verify an existing object's type and ownership, converge configuration, and validate final state.
- Separate syntax/static validation from live execution. Do not apply network changes merely to test a script.

## Standard workflow

### 1. Elevate and check prerequisites

Use a PowerShell administrator check before DISM/Hyper-V/network mutations. For `.bat` launchers, use a UAC self-relaunch pattern. Verify the Hyper-V feature and module before calling Hyper-V cmdlets; if enabling the feature requires reboot, stop cleanly and instruct the operator to rerun afterward.

### 2. Inventory current state

Prefer read-only discovery first:

```powershell
Get-NetAdapter | Select-Object Name,InterfaceDescription,ifIndex,Status,MacAddress,LinkSpeed
Get-NetIPConfiguration
Get-NetRoute -PolicyStore ActiveStore
Get-NetRoute -PolicyStore PersistentStore
Get-VMSwitch
Get-VMNetworkAdapter -ManagementOS
Get-VMNetworkAdapterVlan -ManagementOS
```

Record which interface owns `0.0.0.0/0` before changing anything.

### 3. Build exact desired state

Represent VLANs and addresses as data objects, then iterate. Keep native/untagged and tagged networks explicit. For existing switches and virtual NICs, verify switch type, physical binding, and `SwitchName`; never silently repurpose a conflicting object.

### 4. Configure addressing safely

- Disable DHCP only on workflow-owned virtual interfaces.
- Reject duplicate static IPs found on other interfaces.
- Remove stale addresses only from interfaces owned by the workflow.
- Omit `-DefaultGateway` when isolated VLANs must not compete for the default route.
- Check both IPv4 and IPv6 defaults when the requirement says no gateway.

### 5. Manage routes as exact tuples

Treat a route as destination prefix + interface index + next hop + policy store. Do not remove every route sharing only a prefix. Use `PersistentStore` for routes intended to survive reboot, and inspect `ActiveStore` separately for current forwarding state.

### 6. Verify after mutation

Read back exact target interfaces, VLAN modes, addresses, and routes. Explicitly assert forbidden state, such as a default route on an isolated NIC. A successful cmdlet call alone is not proof of completion.

## Script quality requirements

- `$ErrorActionPreference = 'Stop'` and targeted `-ErrorAction Stop` for required operations.
- Catch terminating errors and return nonzero exit codes.
- Force array shape with `@(...)` when zero/one/many results are possible.
- Avoid output leakage from helper functions by capturing unwanted cmdlet output.
- Comment disruption points and upstream switch assumptions.
- Use full cmdlet names rather than aliases in reusable scripts.
- Keep batch quoting minimal; escape CMD metacharacters inside embedded PowerShell.

## Validation without applying changes

Parse PowerShell with `System.Management.Automation.Language.Parser`. For `.bat` files containing multiline PowerShell, reconstruct the payload by removing CMD continuation carets and unescaping `^|`, then parse it with `ParseInput`. Add static assertions for required VLAN IDs/IPs/routes and forbidden `-DefaultGateway` usage.

## Supporting references

- `references/hyper-v-host-vlan-routing.md` — validated native-plus-tagged Hyper-V management-OS pattern, route-mode toggles, and BAT elevation/validation details.

## Pitfalls

- `Get-NetAdapter -Physical` can return multiple matching USB adapters; ambiguity must be surfaced.
- Creating an external Hyper-V switch can briefly interrupt the bound NIC.
- The upstream switch must carry the native network untagged and requested VLANs tagged.
- A route can remain in `PersistentStore` after an active copy is removed; validate both stores.
- An active-only route may conflict when creating an equivalent persistent route; remove only the exact active-only tuple first.
- Longest-prefix routing still wins: a connected `/24` is preferred over a broader `/16`, but this should be explained rather than assumed to solve all policy requirements.

## Completion report

Report created/changed artifacts, exact paths, static validation results, whether live execution occurred, expected disruption, prerequisites, and the operator's safe execution order. Never claim live network success when only syntax and static checks were performed.
