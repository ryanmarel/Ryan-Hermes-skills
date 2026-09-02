---
name: openwrt-led-operations
description: Use when diagnosing or controlling OpenWrt hardware LEDs.
---

# OpenWrt LED Operations

Diagnose, design, deploy, and verify OpenWrt LED behavior without guessing GPIOs, PHY capabilities, or logical link state.

## Scope

Use for:

- front/status LEDs exposed through `gpio-leds`;
- Ethernet port LEDs exposed by PHY/switch drivers;
- UCI `system` LED sections and Linux LED triggers;
- state-driven WAN, PPPoE, DHCP, mwan3, Wi-Fi, or service indicators;
- preserving behavior in a custom firmware overlay.

Do not use LED experiments as a reason to alter network, firewall, credentials, radio calibration, or firmware partitions.

## Safety Rules

1. Inventory before writing brightness, triggers, GPIOs, DTS, or UCI.
2. Never infer physical position or color from a sysfs name alone; confirm visually or from the DTS/board schematic.
3. Back up `/etc/config/system` and record current trigger/brightness attributes before deployment.
4. Preserve device-tree boot, failsafe, and upgrade aliases until userspace is ready.
5. A static “online” LED must be backed by a structured operational state, not carrier alone.
6. Keep secrets and network identities out of LED logs and test fixtures.
7. Prefer file-level deployment with rollback over flashing a new image merely to test LED behavior.

## 1. Inventory the Runtime

Collect without modifying:

```sh
ubus call system board
for d in /sys/class/leds/*; do
    [ -d "$d" ] || continue
    echo "LED=$(basename "$d")"
    for f in trigger brightness max_brightness device_name link rx tx interval hw_control; do
        [ -r "$d/$f" ] && echo "  $f=$(cat "$d/$f")"
    done
done
uci -q show system
```

Also inspect:

- `/sys/class/net/<device>/carrier` and `speed`;
- device-tree `leds`, aliases, colors, functions, GPIO polarity;
- target `base-files/etc/board.d/01_leds`;
- `/etc/init.d/led` to see which trigger attributes the running image actually applies.

Separate three layers:

1. physical LED/lens and GPIO/PHY channel;
2. Linux LED class node and supported trigger attributes;
3. logical meaning assigned by UCI or a custom controller.

## 2. Diagnose Dark Ethernet Port LEDs

A common failure is a board definition that requests speed-specific modes such as:

```text
link_10 link_100 link_1000 link_2500
```

while the running netdev trigger exposes only:

```text
link rx tx
```

OpenWrt's LED init code skips nonexistent attributes. The result can be `device_name` set, `rx=1`, `tx=1`, but `link=0`, so a connected port remains dark except possibly during traffic.

Verify the actual files under the LED node. If only generic attributes exist, configure the UCI section with:

```text
option trigger 'netdev'
option dev '<physical-netdev>'
option mode 'link rx tx'
```

Then restart `/etc/init.d/led` and verify:

- `device_name` matches the physical port netdev;
- `link=1` for a connected port;
- `rx=1` and `tx=1`;
- visible link and activity behavior.

Do not claim success from sysfs alone; request visual confirmation because a board may expose a logical LED node that is not populated or visible.

If `netdev/link/rx/tx` looks correct but the physical LED stays dark, isolate one connected port without changing network state: save its LED attributes, set `trigger=none`, alternate `brightness=1/0` slowly during a user-visible window, and restore `/etc/init.d/led` through a trap. If manual brightness also produces no light, classify the failure only as below the UCI/netdev layer. Do not over-attribute it to a specific DTS channel, PHY register, polarity, board revision, or hardware fault without discriminating evidence. Search upstream for the same board/symptom, stop the reboot/persistence gate, and avoid raw MDIO writes on a live routing device.

## 3. Map Bicolor Front LEDs

Treat each visible lens as a pair of independent channels. For every pair, document:

- sysfs node for the light/online color;
- sysfs node for the warning color;
- observed optical color through the diffuser;
- physical position;
- assigned service/uplink.

Before enabling a channel, turn both pair members off. This prevents mixed colors or transient overlap:

```sh
echo none > "$white/trigger"
echo 0 > "$white/brightness"
echo none > "$warning/trigger"
echo 0 > "$warning/brightness"
```

Only then apply static or timer state.

## 4. Build a Reliable Link State Machine

Use structured sources:

- physical carrier: `/sys/class/net/<device>/carrier`;
- logical interface: `ubus call network.interface.<name> status`;
- tracked Internet state: `ubus call mwan3 status` with `jsonfilter` over `interfaces.<name>.status`.

Do not parse human-formatted `mwan3 status` output.

Recommended state model:

| Condition | Indicator |
|---|---|
| no carrier, unavailable, or administratively down | warning static |
| carrier present, interface pending/not up | online color blinking |
| interface up, tracking not online | warning blinking |
| interface up and tracking online | online color static |
| incoherent/missing state source | warning fast blink |

Carrier loss and administrative down should be immediate. Debounce only transitions between tracked online and tracked failure, typically requiring two consecutive observations.

## 5. Prefer a Hybrid Controller

For robust dynamic LEDs:

- a procd service reconciles state every 2 seconds and uses respawn;
- an iface hotplug hook requests immediate one-shot reconciliation;
- an atomic `mkdir` lock prevents loop/hotplug races;
- writes are idempotent;
- `--dry-run` prints symbolic states only and writes neither sysfs nor runtime state;
- `TERM`/`INT` leaves warning-safe output and removes the lock.

Hotplug should filter explicitly to the intended interfaces. Test exclusivity dynamically: allowed interface names must invoke exactly once, while LAN, empty, and unknown names invoke zero times.

## 6. Test Without Hardware First

Create a host-side shell harness with overridable roots and fake commands:

```sh
AX6000_LED_SYSFS_ROOT=/tmp/fake/sys/class/leds
AX6000_NET_SYSFS_ROOT=/tmp/fake/sys/class/net
AX6000_LED_RUN_ROOT=/tmp/fake/run
PATH=/tmp/fake/bin:$PATH
```

Tests should cover:

- every resolver state;
- every static/timer rendering value;
- both debounce directions;
- immediate down/fault/negotiating behavior;
- candidate cleanup;
- each physical bicolor mapping;
- dry-run non-mutation of sysfs and runtime files;
- concurrent one-shot lock behavior;
- real loop shutdown under both `TERM` and `INT`;
- hotplug allowed and forbidden interfaces.

Use mutation checks for test gaps: temporarily introduce a forbidden hotplug branch or wrong LED mapping and prove the suite fails, then restore before commit.

## 7. Deployment and Rollback

Before installation:

1. verify board identity;
2. confirm management, uplinks, firewall, and Wi-Fi are healthy;
3. save `/etc/config/system` and LED attributes;
4. create the rollback directory with no-clobber semantics and retain its exact path in the same deployment transaction—do not rediscover “the latest” backup by sorting timestamp names, because an uncommissioned router may still have a 1970 clock;
5. stage files under `/tmp`;
6. run `sh -n` remotely;
7. run real-state dry-run and prove no attributes changed;
8. copy files with explicit modes; minimal OpenWrt images may require a verified `cp` + `chmod` fallback instead of the `install` utility;
9. apply only named LED UCI sections;
10. restart the stock LED service before starting the custom late controller, so board-default triggers cannot overwrite the controller immediately;
11. start the service;
12. verify service, LEDs, uplinks, management, exact rollback path, and deployed hashes.

If stock board-default UCI sections and the custom controller target the same sysfs channel, retain a deterministic ownership order: `/etc/init.d/led` applies defaults first, then the late custom controller reconciles the dynamic state. Verify this ordering after service reload and reboot rather than deleting boot/failsafe aliases casually.

Rollback must stop/disable the custom service, remove its hook/executable, restore `/etc/config/system`, restart `/etc/init.d/led`, and restore a safe running indicator.

## 8. Live Validation

Exercise links independently with guaranteed restoration traps:

- both online baseline;
- WAN1 down/restored while WAN2 carries traffic;
- WAN2 down/restored while WAN1 carries traffic;
- tracking failure with carrier retained;
- service restart;
- controlled reboot after all live gates pass.

Validate both sysfs and what the user sees. A complete report includes symbolic state, trigger, brightness, timer values, service status, port link attributes, non-regression checks, rollback path, and artifact hash—never credentials or public identities.

## Firmware Overlay

For persistence in rebuilt OpenWrt images, place scripts under the top-level `files/` overlay and audit the generated SquashFS byte-for-byte. Do not flash merely to validate inclusion; file-level live deployment can validate behavior first.

## Case References

- See `references/xiaomi-ax6000-dualwan-leds.md` for the RA72 front/port LED mapping, state model, and the generic trigger mismatch discovered on a pre-DWMAC OpenWrt baseline.
- See `references/xiaomi-ax6000-port-led-upstream-defect.md` for the live manual-brightness reproduction, upstream issue corroboration, limits of causal attribution, and the rule that sysfs success is not optical success.
