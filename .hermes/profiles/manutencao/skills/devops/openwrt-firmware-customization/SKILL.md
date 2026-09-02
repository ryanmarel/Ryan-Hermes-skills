---
name: openwrt-firmware-customization
description: Build, inspect, and validate custom OpenWrt router firmware images with ImageBuilder, device metadata checks, package inclusion, overlay configs, and safe flashing guidance.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [openwrt, firmware, imagebuilder, router, mwan3, dual-wan, sysupgrade]
---

# OpenWrt Firmware Customization

Use this skill when the user asks to compare router firmware images, determine whether an OpenWrt image matches a device, add packages/configuration to a firmware image, build with ImageBuilder or a full OpenWrt source tree, troubleshoot pinned-revision builds on modern hosts, or forensically validate an embedded Initramfs before hardware testing.

## Core principles

- Verify device compatibility from the firmware itself before building or recommending a flash:
  - `file <image>`
  - `tar -tvf <sysupgrade.bin>` for OpenWrt sysupgrade tar images
  - `strings -a <image> | grep -Ei 'metadata_version|supported_devices|board|xiaomi|ipq|model|hardware'`
  - unpack OpenWrt rootfs and inspect `/etc/openwrt_release`, `/etc/board.d/*`, `/etc/apk/world` or opkg status if available.
- Keep metadata authorities distinct: extracted sysupgrade `CONTROL` is authoritative for fields it actually carries (often only `BOARD`), while build-output `profiles.json` is the source for profile-level `supported_devices` and generated image records. Never require `CONTROL.SUPPORTED_DEVICES` unless the real artifact contract proves that field exists.
- Distinguish image types clearly:
  - `sysupgrade.bin` is normally for a router already running OpenWrt.
  - `factory.*` / `initramfs.*` images are for device-specific install/recovery workflows and must match the documented procedure.
- Never imply load balance is link bonding. `mwan3` balances per flow/session; one TCP/UDP flow is still limited by the selected WAN link. Multiple flows can use both links.
- Distinguish configuration success from uplink success: committed UCI, enabled services, and loaded mwan3 policies do not prove carrier, DHCP lease, PPP authentication, Internet routing, NAT, balance, or failover. Test those separately with real connected uplinks.
- Treat Wi-Fi enablement as security and regulatory commissioning, not merely `disabled=0`: never expose the default open AP, provision PSKs through local hidden input, verify authorized clients plus DHCP without printing identities, and measure effective txpower against the actual country/channel/BDF limits before changing regdomain.
- Treat LED work as hardware inventory plus state-machine commissioning: map DTS channels to physical lenses, inspect the live trigger attributes actually exposed by the kernel, distinguish carrier from logical/mwan3 health, preserve boot/failsafe aliases, and require visual confirmation. A UCI mode that names unsupported speed attributes can silently leave generic `link=0` and keep port LEDs dark.
- For dual-WAN routers with DSA ports, define the LAN bridge explicitly so the converted WAN port is removed from LAN.
- Include verification artifacts in the final output: generated path, `sha256sum`, OpenWrt metadata, included packages, and extracted overlay configs.
- For SAFE/PERFORMANCE or other controlled variant comparisons, keep the release gate byte-strict: inventory path/type/mode/size/hash and symlink targets, exclude only the exact explicitly approved file, investigate every other difference, and report an approved-config PASS separately from whole-rootfs equivalence. Never normalize keys, package metadata, timestamps, build IDs, content IDs, or worktree paths into a PASS verdict. When strict equality outside one overlay file is required, use one protected SAFE full build followed by PERFORMANCE rootfs/image assembly from the unchanged, all-APK-hash-gated package universe; independent full builds are not an acceptable equivalence architecture.

## Firmware inspection workflow

1. List and fingerprint firmware files:

```bash
stat -c '%n | %s bytes | %y' *.bin *.ubi 2>/dev/null
file *.bin *.ubi 2>/dev/null
sha256sum *.bin *.ubi 2>/dev/null
```

2. For an OpenWrt sysupgrade tar image:

```bash
tar -tvf openwrt-*-sysupgrade.bin
mkdir -p /tmp/openwrt-fw && tar -xf openwrt-*-sysupgrade.bin -C /tmp/openwrt-fw
cat /tmp/openwrt-fw/*/CONTROL
strings -a openwrt-*-sysupgrade.bin | grep -m1 'metadata_version'
```

3. Extract rootfs for package/config checks:

```bash
unsquashfs -q -d /tmp/openwrt-root /tmp/openwrt-fw/*/root || true
sed -n '1,80p' /tmp/openwrt-root/etc/openwrt_release
sed -n '1,120p' /tmp/openwrt-root/etc/board.d/02_network
find /tmp/openwrt-root -iname '*mwan*' -o -iname '*multiwan*'
```

## ImageBuilder workflow

1. Download the matching ImageBuilder for the target, e.g.:

```bash
wget https://downloads.openwrt.org/snapshots/targets/<target>/<subtarget>/openwrt-imagebuilder-<target>-<subtarget>.Linux-x86_64.tar.zst
tar --zstd -xf openwrt-imagebuilder-*.tar.zst
```

2. Confirm the profile exists:

```bash
make info | grep -A30 -B5 -i '<device-or-profile>'
```

3. Check package availability in the correct architecture feed. Modern snapshots may use APK package indexes/files, not OPKG.

4. Build with an overlay:

```bash
make image PROFILE=<profile> \
  FILES=/path/to/files \
  PACKAGES="mwan3 luci luci-app-mwan3 luci-i18n-mwan3-pt-br ip-full" \
  BIN_DIR=/path/to/output
```

5. If the ImageBuilder prerequisite check requires GNU awk, use `gawk` (install it or place a local `awk` symlink to `gawk` in PATH). Do not record a permanent claim that ImageBuilder is broken; the durable fix is to provide GNU awk.

## ImageBuilder initramfs verification gate

Do not assume that `FILES=` and `PACKAGES=` customize every artifact emitted by ImageBuilder. On some targets, the device recipe builds `initramfs-factory.*` with `append-image-stage initramfs-uImage.itb`; under `IB`, that command copies a prebuilt kernel-embedded initramfs from `STAGING_DIR_IMAGE` while only the squashfs root is rebuilt from `TARGET_DIR`.

Before labeling an ImageBuilder initramfs as custom:

1. Build two variants with a meaningful overlay/package difference and separate output directories.
2. Compare initramfs and squashfs hashes. Identical initramfs outputs alongside changed squashfs outputs show that customization bypassed initramfs.
3. Inspect the target device recipe and `include/image-commands.mk` for the `IB` implementation of `append-image-stage`.
4. Hash the staged `*-initramfs-uImage.itb` and compare it with the same member extracted from the untouched ImageBuilder archive.
5. Inspect the FIT and embedded CPIO. Verify actual config paths, first-boot scripts, packages, services, and release metadata inside the initramfs itself; the generated squashfs manifest is not proof.

If a genuinely customized initramfs is required, use a full OpenWrt source build with `CONFIG_TARGET_ROOTFS_INITRAMFS`, then extract and verify the embedded root before flashing. See `references/imagebuilder-prebuilt-initramfs-analysis.md` for the forensic workflow and interpretation boundaries.

## Dual-WAN + mwan3 overlay pattern

- `/etc/config/network`:
  - keep physical WAN as `wan` with a lower metric.
  - move the selected LAN port out of `br-lan`.
  - create `wan2` on that port with DHCP and a higher metric.
  - never ship PPPoE username/password placeholders; omit credential options and stage the interface disabled until credentials are provisioned through a locally tested hidden-input helper.
  - do not reuse credentials pasted into chat or place secrets in argv/environment/tool logs; prompt again locally, hand off through a `0600` temporary file/stdin, remove it, and verify only non-secret state.
  - do not combine PPPoE `ipv6 auto` with an explicit DHCPv6 child on `@wan`; on implementations where omitted `ipv6` also defaults to automatic mode, set `ipv6 1` explicitly when managing `wan6` explicitly.
  - keep a converted secondary WAN IPv4-only initially; add `wan2_6` only after deliberate provider-specific validation, and do not bind it directly to the physical port by default.
  - preserve/generate a unique ULA instead of hardcoding one reusable prefix.
- `/etc/config/firewall`:
  - add `wan2` to the WAN zone and add `wan2_6` only when secondary-WAN IPv6 is deliberately implemented and validated.
  - keep masquerade and MTU fix enabled.
  - avoid anonymous-section indices such as `firewall.@zone[1]`; use a named section or resolve it by its `name` option.
- `/etc/config/mwan3`:
  - define `interface wan` and `interface wan2` with multiple tracking IPs and an intentional reliability threshold.
  - define weighted members matching approximate capacity.
  - define a balanced policy and optional failover policies with an explicit `last_resort` decision.
  - add a default rule with an explicit address family.
  - remember that TCP-only HTTPS stickiness does not cover QUIC/UDP 443; add sticky behavior only for a tested application requirement.
- Prefer complete static overlays *or* a minimal migration script, not both. Add `/etc/uci-defaults/99-...` only for idempotent named-section changes or service enablement; avoid unnecessary first-boot firewall restarts and network reloads.

## First-install and recovery safety

- For stock-to-OpenWrt installs, preserve the authoritative two-stage sequence. On Xiaomi AX6000/RA72, boot `initramfs-factory.ubi` first, then make OpenWrt persistent with the documented `squashfs-sysupgrade.bin` and `sysupgrade -n -v`; do not assume `squashfs-factory.ubi` is the second stage.
- Keep the first-stage initramfs management-safe. Prefer the default LAN mapping and defer LAN-to-WAN2 conversion until persistent sysupgrade unless alternate management access has been proven. Because that default stage bridges all LAN ports, disconnect any upstream/DHCP cable from the future WAN2 port before boot or SSH diagnosis; otherwise the upstream L2 segment is temporarily part of management.
- Diagnose first-stage SSH without self-induced noise: establish carrier and ICMP, allow Dropbear host-key/startup work to settle, then make one authenticated attempt. Repeated unauthenticated banner probes can consume startup slots and hide the original failure.
- PHY carrier and port LEDs are not sufficient boot validation. Require ARP/DHCP/ICMP/SSH/HTTP evidence from OpenWrt userspace.
- For operator-assisted power-cycles, use a two-phase handshake: leave the router powered off, verify `carrier=0`/`NO-CARRIER`, then authorize reconnection and monitor `carrier=1` plus service reachability. Continuous `carrier=1` means the power removal did not occur; do not misdiagnose it as recovery failure or reflash.
- Before flashing, create and size-check physical MTD backups, archive them, and compute SHA256 checksums.
- Treat installer/exploit success banners as provisional. Re-authenticate and verify the expected service and slot before proceeding.
- If LAN is unreachable, perform passive DHCP/TFTP discovery before serving a recovery image. Xiaomi recovery filenames can be derived from the DHCP lease, so capture the actual TFTP RRQ instead of hardcoding a filename.

## Upstream compatibility audit for boot failures

When a device-specific image parses and flashes correctly but does not expose userspace networking, audit the exact snapshot rather than treating profile recognition as runtime proof:

1. Read the exact revision/date, kernel/vermagic, profile, supported device, image size, and size limit from generated metadata and logs.
2. Compare the current target DTS and image recipe with the original device-support commit.
3. Inspect intervening upstream history for recent Ethernet/DSA/GMAC/PHY, flash-layout, compression, or upgrade-script changes.
4. Separate preparation/write evidence from boot evidence: installer parsing, compatible strings, inactive-slot selection, checksum/readback, and slot activation do not prove that Linux reached userspace.
5. Rank hypotheses by symptom fit. Total absence of router-originated L2 traffic across every management port points below firewall, mwan3, PPPoE, and DHCP configuration.
6. Use a controlled A/B image or serial boot logs before declaring an upstream regression proven.

For a minimal discriminating first stage, use an unmodified profile and upstream LAN defaults, omit feature packages and overlays, and pin a known-good revision. Build the persistent sysupgrade from the same revision and defer custom networking to that second stage.

## Validation checklist

After building, extract and verify the generated image:

```bash
tar -xf output-sysupgrade.bin -C /tmp/verify-fw
unsquashfs -q -d /tmp/verify-root /tmp/verify-fw/*/root || true
strings -a output-sysupgrade.bin | grep -m1 'metadata_version'
cat /tmp/verify-fw/*/CONTROL
grep -E '^(mwan3|luci|luci-app-mwan3|ip-full) ' output.manifest
sed -n '1,220p' /tmp/verify-root/etc/config/network
sed -n '1,260p' /tmp/verify-root/etc/config/mwan3
sha256sum output-sysupgrade.bin output-factory.* 2>/dev/null
```

## References

- `references/dualwan-traffic-optimization-evidence.md` — evidence tiers and claim-to-gate workflow for MWAN3 weight changes and SQM/CAKE preparation: repeatable per-uplink measurements, live-vs-local review boundaries, sanitized pre/post rollback evidence, kernel ABI safety, and precise `LIVE_APPLIED_PARTIAL_SAFE` / `PREPARED_NOT_ACTIVE` / `NOT_RELEASED` verdicts.
- `references/dualwan-sqm-safe-performance-variant-builds.md` — reproducible SAFE/PERFORMANCE full-source variants: one protected SAFE full build, all-APK pre/post hash gate, common-package PERFORMANCE assembly, deterministic SQM rendering, descriptor-safe strict rootfs comparison, FD-bound no-overwrite promotion records, independent review, and hardware-gate precedence over any future compatibility-only `sysupgrade -T`.
- `references/fd-bound-artifact-promotion-gates.md` — class-level fail-closed promotion design: descriptor-bound selection, independent semantic authority, retained no-cleanup evidence, anonymous no-overwrite records, atomic signal commit points, pidfd-safe teardown, and deterministic same-UID race probes.
- `references/openwrt-led-runtime-controller-debugging.md` — inventory and repair of GPIO/PHY/netdev LEDs, diagnosis of unsupported speed-mode attributes that leave `link=0`, bicolor front-lens mapping, structured ubus/mwan3 state machines, hybrid procd+hotplug controllers, rollback, fake-sysfs TDD for bidirectional debounce, WAN2 mapping, no-mutation dry-run, lock/signal shutdown, executable fake-root testing for `uci-defaults`/`board_name`, minimal-target transfer/install capability fallbacks with hash verification, exact overlay versioning, coordination-artifact hygiene, and visual/live validation gates.
- `references/openwrt-wifi-secure-commissioning-regulatory-power.md` — secure radio enablement with hidden local PSK handoff, fake-secret self-tests, AP/client/DHCP verification without identity leakage, and measured country/channel/BDF txpower comparison instead of assuming a foreign regdomain is stronger.
- `references/dual-wan-live-commissioning-and-safe-secrets.md` — post-build commissioning workflow: locally protected PPPoE provisioning, fake-secret helper self-test, structured/sanitized PPP diagnosis, WAN/LAN overlap rejection, per-uplink probes, guaranteed-restore failover tests, mwan3 weight interpretation, and redacted evidence reports.
- `references/dual-wan-mwan3-static-config-audit.md` — audit checklist for carrying an old dual-WAN overlay onto a pinned baseline: artifact/version separation, DSA conversion, credential-free PPPoE staging, IPv6 semantics, firewall section safety, mwan3 behavior, and first-boot verification.
- `references/pinned-source-package-symbol-audit.md` — non-destructive package/Kconfig mapping for historical OpenWrt revisions: time-matched feed snapshots, direct vs transitive symbols, LuCI language aliases/catalogs, and deterministic mwan3 provider selection on firewall4/nftables.
- `references/full-source-modern-host-and-initramfs-validation.md` — full-source pinned-revision workflow for modern hosts: serial failure isolation, m4/GCC15/GDB/ncurses compatibility, coherent baseline selection, minimal first-stage configuration, and forensic UBI→FIT→kernel→DTB→CPIO validation with precise evidence states.
- `references/full-source-squashfs-overlay-audit.md` — deterministic host-test/check/single-build gate for proving that full-source `files/` overlays are byte-identical in the generated sysupgrade SquashFS, including `tee` exit-code preservation, narrowly bounded unprivileged `/dev/console` extraction handling, and unbooted-image evidence language.
- `references/fixture-driven-static-image-auditing.md` — fixture-driven Python auditor pattern for extracted OpenWrt rootfs images: separate `CONTROL` board authority from `profiles.json` supported-device/image authority, reject duplicate keys/non-standard constants/malformed records fail-closed, archive per-variant metadata with absent/symlink/duplicate coverage, validate package/module/overlay content, emit hash-only JSON summaries, preserve canonical report chronology with command/exit evidence, prove contract changes RED/GREEN, and distinguish broad `make check` warnings from exit status.
- `references/reproducible-vendor-kernel-module-timestamps.md` — trace `.ko` timestamp deltas from byte offsets through Kbuild `.cmd` files and leaf objects to vendor Make variables, then override them minimally from `SOURCE_DATE_EPOCH` and verify with two clean byte-identical package builds.
- `references/reproducible-elf-path-and-build-id.md` — diagnose independent ELF worktree-path mechanisms: Meson RPATH strings orphaned during install and GNU build-ID drift inherited from unmapped musl CRT DWARF; includes producer-level fixes and minimal RED/GREEN probes.
- `references/imagebuilder-prebuilt-initramfs-analysis.md` — class-level forensic workflow for proving when ImageBuilder copies an upstream prebuilt kernel-embedded initramfs instead of applying `FILES=`/`PACKAGES=`, including FIT/CPIO inspection and runtime-evidence boundaries.
- `references/openwrt-firststage-ssh-reset-diagnosis.md` — diagnose first-stage SSH resets with packet-captured banners and local-process correlation; isolate ports temporarily restored to the LAN, stop stale connection generators before retrying, and distinguish OpenWrt failsafe from bootloader recovery.
- `references/xiaomi-ax6000-ra72-dual-wan-mwan3.md` — worked pattern for Xiaomi AX6000/RA72: compare stock RA72 firmware to OpenWrt `xiaomi_ax6000`, build OpenWrt with `mwan3`, convert LAN1 to WAN2, and validate the generated images.
- `references/xiaomi-ax6000-stock-preflight-xmir.md` — stock-firmware preflight for RA72: verify Ethernet path and stock API identity, handle an uninitialized router, validate current XMiR-Patcher model support, hide the local web-password prompt, test that narrow change with mocked networking, and require backup before any flash write.
- `references/xiaomi-ax6000-stock-to-openwrt-xmir.md` — complete stock Xiaomi 1.0.122 → OpenWrt transition: authenticated SSH verification, physical-MTD backup, XMiR write-disabled dry-run, inactive-slot Initramfs flashing, first-stage LAN1/upstream isolation, restrained Dropbear diagnosis, and the LAN1→WAN2 post-persistence DHCP pitfall.
- `references/xiaomi-ax6000-first-install-recovery.md` — authoritative two-stage installation sequence, management-safe first-stage images, XMiR/backup verification, passive DHCP/TFTP discovery with lease-derived filenames, validated stock-image serving, U-Boot success-loop analysis, and safe manual power-cycle/cleanup.
- `references/xiaomi-ax6000-initramfs-upstream-compatibility-audit.md` — exact-revision audit method for a validly flashed but unreachable initramfs, including upstream DTS/history comparison, evidence-based hypothesis ranking, size checks, and a minimal discriminating rebuild design.

## Stock-to-OpenWrt transition gate

When the target is still running Xiaomi stock firmware, do not jump from image validation directly to flashing. First determine the live stock hardware/version/initialization state, confirm whether SSH is already available, protect the local web-admin password from chat and logs, enable access with a currently compatible device-specific method, and create a verified full partition backup. Treat tool model recognition and a successful secret-input test as preflight evidence only—not proof that the exploit or firmware installation succeeded.

For dual-slot devices, locate the upstream device-support commit or current official device documentation and preserve its exact image sequence. Dry-run the exact Initramfs image through the same installer with writes disabled. Require evidence for device compatibility, install method, current slot, inactive target slot, and the exact prepared flash command. After the real write, verify the flashed checksum and boot-slot variable before treating reboot as safe. For Xiaomi AX6000/RA72, upstream commit `d7f9e240c2` documents Initramfs UBI first and `sysupgrade -n -v <squashfs-sysupgrade.bin>` from the running Initramfs as the persistent second stage.

If post-reboot carrier is present but LAN does not answer, use a static management IP plus packet capture before declaring a DHCP or port-mapping issue. A capture containing only unanswered PC-originated ARP, with no OpenWrt SSID or IPv6 neighbor, indicates that router userspace networking did not come up. On XMiR-managed dual-slot devices, inspect the actual boot flags: setting `flag_boot_success=1` can prevent automatic fallback when the kernel verifies but userspace/networking fails.

When inspecting bootloader environment backups for recovery variables, filter narrowly. Full NVRAM/U-Boot environment output can contain device credentials and keys and must not be printed into chat or general logs.

## Pitfalls

- Do not use a `sysupgrade.bin` directly over stock OEM firmware unless the documented install method says so.
- A textual exploit banner such as `SSH activated` is not sufficient; require an authenticated command through the tool's SSH client or a real SSH session. Modern OpenSSH may need a narrowly scoped `HostKeyAlgorithms=+ssh-rsa` diagnostic for old stock Dropbear.
- Validate and archive every physical MTD partition before writing. Logical UBI pseudo-MTD entries may be empty or unreadable and must be reported separately rather than confused with missing physical backups.
- If a custom image converts LAN1 to WAN2, management DHCP disappears on LAN1 after OpenWrt boots even though carrier remains up. Move the cable to a port still in `br-lan` (typically LAN2/LAN3) before diagnosing a boot failure.
- Do not leave a converted WAN port inside the LAN bridge; remove it from `br-lan` before assigning it to `wan2`.
- LuCI/package presence in the final image must be verified from the generated manifest and extracted rootfs, not assumed from the build command. For a kernel-embedded initramfs, verify its own `/etc/apk/world` and files: the squashfs manifest may describe a different root. If `uhttpd`/LuCI are absent, HTTP failure is expected and is not boot-failure evidence; test DHCP, ARP, ICMP, and Dropbear SSH instead.
- When extracting FIT members, use `dumpimage` or an FDT parser against a temporary copy. Do not improvise `mkimage -o` extraction syntax against the only source artifact; it can truncate the input. Preserve and re-check source size, SHA256, and timestamp.
- OpenWrt SNAPSHOT versions move quickly; ImageBuilder, packages, and kernel kmods must come from the same snapshot/target to avoid dependency mismatch.
