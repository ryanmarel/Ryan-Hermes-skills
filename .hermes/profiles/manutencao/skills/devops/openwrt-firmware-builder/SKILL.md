---
name: openwrt-firmware-builder
description: Build and verify custom OpenWrt firmware images with ImageBuilder, including device compatibility checks, package inclusion, overlay configs, and multi-WAN/mwan3 customizations.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [openwrt, firmware, imagebuilder, router, mwan3, dual-wan]
---

# OpenWrt Firmware Builder

Use this skill when the user asks to inspect router firmware, compare OEM vs OpenWrt images, add packages/features, customize `/etc/config/*`, or build a flashable OpenWrt image with ImageBuilder.

## Safety rules

- Firmware flashing can brick hardware. Do not tell the user an image is safe to flash unless you verified target/profile metadata and explain the correct image type.
- Distinguish image types clearly:
  - `sysupgrade.bin`: normally for routers already running OpenWrt.
  - `factory.*`: normally for installation from OEM/recovery paths when the device procedure supports it.
  - `initramfs.*`: for temporary boot/recovery/install workflows when applicable.
- Never assume a `sysupgrade.bin` can be flashed directly from stock/OEM firmware.
- Preserve original firmware files; do not overwrite them.
- Always compute SHA256 of generated artifacts.
- When generating feed indexes offline by invoking `make -f include/scan.mk` directly, export `TOPDIR` as the absolute OpenWrt source root (matching `scripts/feeds`); otherwise includes resolve from `/include/...`. Keep `TMP_DIR` explicit and add a regression check for this environment contract before the real build.
- OpenWrt host prerequisite checks require a package-safe umask (normally `022`) and GNU implementations of tools such as `awk` and `install`. Keep sensitive snapshots/artifacts private with `077`, but run feed/build subprocesses under `022`. On distributions that default to uutils, prefer a process-local `ginstall` alias to an existing GNU `gnuinstall`; do not replace essential system coreutils backends merely for a firmware build. Verify `gawk` and ncurses development headers in a clean worktree before long builds.
- **ImageBuilder initramfs trap:** many ImageBuilder archives ship a precompiled `staging_dir/target-*/image/*-initramfs-uImage.itb`. In that case, `make image FILES=... PACKAGES=...` customizes the SquashFS rootfs but merely wraps the precompiled Initramfs; it does **not** put the overlay or extra packages into `initramfs-factory.ubi`. Prove customization by extracting the UBI → FIT → compressed kernel → embedded CPIO. Never infer it from the output filename or SquashFS manifest.
- Keep first-stage/bootstrap and persistent customization separate. For bootstrap, prefer the official device-specific `initramfs-factory.ubi` from the same current profile, verify it against `profiles.json`, and retain all official LAN ports. Apply dual-WAN/mwan3 only after management LAN and SSH work.
- If exact installation method is not known, say so and recommend device-specific OpenWrt installation instructions plus serial/TFTP/unbrick readiness.

## Workflow

### 1. Locate and identify images

```bash
cd ~/Downloads
stat -c '%n | %s bytes | %y' *.bin *.ubi 2>/dev/null || true
file <firmware>
sha256sum <firmware>
strings -a <firmware> | grep -Ei 'openwrt|metadata_version|supported_devices|board|model|hardware|xiaomi|ra72|ipq|mt76|mediatek' | head -200
```

For OpenWrt sysupgrade tar images:

```bash
tar -tvf openwrt-*-sysupgrade.bin | sed -n '1,80p'
mkdir -p /tmp/fw_openwrt
tar -xf openwrt-*-sysupgrade.bin -C /tmp/fw_openwrt
cat /tmp/fw_openwrt/*/CONTROL
strings -a openwrt-*-sysupgrade.bin | grep -m1 'metadata_version'
```

### 2. Extract rootfs and inspect packages/configs

```bash
unsquashfs -q -d /tmp/openwrt_root /tmp/fw_openwrt/*/root || true
cat /tmp/openwrt_root/etc/openwrt_release
cat /tmp/openwrt_root/etc/apk/world 2>/dev/null || true
cat /tmp/openwrt_root/usr/lib/opkg/status 2>/dev/null || true
sed -n '1,200p' /tmp/openwrt_root/etc/board.d/02_network
find /tmp/openwrt_root -iname '*mwan*' -o -iname '*multiwan*'
```

Check whether requested packages/features are already present:

```bash
grep -RIlE 'mwan3|multiwan|load_balance|load balanc|policy' /tmp/openwrt_root 2>/dev/null | head -100
```

### 3. Download matching ImageBuilder

Read metadata from the existing OpenWrt image:

- `target`: e.g. `qualcommax/ipq50xx`
- `board/profile`: e.g. `xiaomi_ax6000`
- `revision`: note snapshot revisions can move; use current official ImageBuilder when exact revision is unavailable.

Example:

```bash
mkdir -p ~/openwrt-<device>-custom
cd ~/openwrt-<device>-custom
wget https://downloads.openwrt.org/snapshots/targets/<target>/openwrt-imagebuilder-<target-with-dash>.Linux-x86_64.tar.zst
tar --zstd -xf openwrt-imagebuilder-*.tar.zst
cd openwrt-imagebuilder-*
make info | grep -A30 -B5 -i '<profile-or-device>'
```

If ImageBuilder requires GNU awk and only `mawk` exists, use a local extracted Debian package when sudo is unavailable:

```bash
mkdir -p ~/local-debs/gawk ~/local-bin
cd ~/local-debs
apt-get download gawk
dpkg-deb -x gawk_*.deb ~/local-debs/gawk
ln -sf ~/local-debs/gawk/usr/bin/gawk ~/local-bin/awk
PATH=~/local-bin:~/local-debs/gawk/usr/bin:$PATH awk --version | head
```

If an older OpenWrt tree builds `tools/m4` 1.4.20 on a modern glibc host and fails in generated `stdlib.h` around `bsearch` with `expected identifier or '(' before '_Generic'`, treat it as a host gnulib compatibility issue. Inspect newer OpenWrt history for a host-tool-only update. Upstream commit `ce9a0ff3fb` updates only `tools/m4/Makefile` to m4 1.4.21 and fixes this class of failure without changing target/kernel/DTS code. Apply the exact upstream commit when compatible, verify `m4-1.4.21.tar.gz` SHA-256 `38ae59f7a30bf9c108193cc5c25fbb06014f21e230c7ede2eff614f7b7c37ed8`, then run:

```bash
make tools/m4/compile -j1 V=sc
make check -j1 V=s
```

Only resume `make world` if both succeed.

For older OpenWrt trees on a GCC 15 host, `toolchain/gdb` may fail while compiling bundled readline with errors such as `too many arguments to function 'tputs'` or `tgoto`; GCC 15 defaults to GNU23/C23, where `extern int fn()` means no parameters. Upstream OpenWrt commit `78d517a18c` fixes this by adding `HOST_CFLAGS += -std=gnu17` only to `toolchain/gdb/Makefile`. Apply the exact upstream fix when the cross-GDB is genuinely needed, clean only `toolchain/gdb`, and retry it serially.

If that retry then fails with `no enhanced curses library found; disable TUI`, do not globally inject ncurses paths into the full build. For a minimal firmware where cross-GDB is unnecessary, disable it through Kconfig: set `CONFIG_DEVEL=y`, `CONFIG_TOOLCHAINOPTS=y`, and `# CONFIG_GDB is not set`, then run `make defconfig` and verify the choice persists. `TOOLCHAINOPTS` exposes the otherwise hidden GDB prompt; editing only `CONFIG_GDB` while `TOOLCHAINOPTS` is hidden causes `defconfig` to restore its default `y`. This does not remove target SSH (`dropbear`) or affect the firmware runtime.

If a full-source build (not ImageBuilder) lacks host ncurses headers, a locally extracted `libncurses-dev` can be used only for the initial prerequisite/config generation. Do **not** leave `CPATH`, `LIBRARY_PATH`, or a custom `staging_dir/host/bin/gcc` wrapper active for `make world`: they can inject the host ncurses headers into OpenWrt's internal ncurses build and fail with errors such as `unknown type name 'cchar_t'`. After `make defconfig`/`make prereq`, restore `staging_dir/host/bin/gcc` to the system compiler, unset those variables, and verify with:

```bash
make package/libs/ncurses/host/compile -j1 V=sc
make -j$(nproc)
```

### 4. Kernel-module build and APK ABI gate

When enabling a new `kmod-*` in a full-source tree, changing only `.config` and running `make package/kernel/linux/compile` is insufficient if the target kernel was already built. It can produce an APK that passes package verification but contains no `.ko` payload. Use this sequence:

```bash
make defconfig
make target/linux/compile -j"$(nproc)" V=s
make package/kernel/linux/compile -j"$(nproc)" V=s
```

Then require all of these checks before staging:

- the expected module exists under both the kernel build tree and the package `ipkg-*` directory;
- the kmod APK has a plausible non-empty payload size;
- APK verification passes;
- after installation on a compatible target, `modprobe` works and a harmless probe (for example a temporary CAKE qdisc on `lo`, immediately removed) passes.

OpenWrt kernel APK dependencies include a hash derived from the kernel configuration. Enabling a new module can change that hash even when `uname -r` stays identical. Compare the running virtual `kernel=` dependency with the candidate kmod dependency. If they differ:

- do **not** use `apk --force-broken-world`;
- do **not** manually inject or `insmod` the mismatched module;
- revert any userland staging and confirm `/etc/apk/world` matches its backup;
- build a complete firmware containing the kernel and kmods together;
- validate the image/rootfs and `sysupgrade -T`, then wait for an authorized reboot/sysupgrade window.

A matching version string such as `6.12.33-r1` alone is not proof of ABI compatibility.

### 5. Check remote package availability

For APK-based snapshots:

```bash
for feed in base packages luci routing telephony; do
  curl -L -s https://downloads.openwrt.org/snapshots/packages/<arch>/$feed/ \
    | grep -Eio 'href="[^"]*(mwan3|luci-app-mwan3|ip-full)[^"]*\.apk"'
done
```

For OPKG-based releases, inspect `Packages.gz`:

```bash
curl -L -s <feed-url>/Packages.gz | gzip -dc | grep -E '^Package: (mwan3|luci-app-mwan3|ip-full)$|^Version:'
```

### 6. Create overlay files

Put overlay under a separate directory, e.g. `~/openwrt-<device>-custom/files`.

For Xiaomi AX6000/RA72 dual-WAN load balance, the following is a **persistent/final-stage design pattern, not a hardware-validated first-stage configuration**. Do not include it in bootstrap Initramfs. Preserve `lan1 lan2 lan3` during first-stage testing; only repurpose `lan1` after OpenWrt management access is proven:

`files/etc/config/network`:

```uci
config interface 'loopback'
	option device 'lo'
	option proto 'static'
	option ipaddr '127.0.0.1'
	option netmask '255.0.0.0'

config globals 'globals'
	option ula_prefix 'fd00:6000:6000::/48'

config device
	option name 'br-lan'
	option type 'bridge'
	list ports 'lan2'
	list ports 'lan3'

config interface 'lan'
	option device 'br-lan'
	option proto 'static'
	option ipaddr '192.168.1.1'
	option netmask '255.255.255.0'
	option ip6assign '60'

config interface 'wan'
	option device 'wan'
	option proto 'dhcp'
	option metric '10'

config interface 'wan6'
	option device 'wan'
	option proto 'dhcpv6'
	option metric '10'

config interface 'wan2'
	option device 'lan1'
	option proto 'dhcp'
	option metric '20'

config interface 'wan2_6'
	option device 'lan1'
	option proto 'dhcpv6'
	option metric '20'
```

`files/etc/config/firewall`: include `wan2` and `wan2_6` in WAN zone and enable NAT:

```uci
config zone
	option name 'wan'
	list network 'wan'
	list network 'wan6'
	list network 'wan2'
	list network 'wan2_6'
	option input 'REJECT'
	option output 'ACCEPT'
	option forward 'REJECT'
	option masq '1'
	option mtu_fix '1'
```

For mixed-auth WANs, do not embed real PPPoE credentials in firmware. Use placeholders or leave PPPoE to be configured after first boot. A common safe variant is physical `wan` as PPPoE with `ppp`/`ppp-mod-pppoe` included, and `lan1` as `wan2` DHCP. Add explicit `wan6` using `option device '@wan'` when PPPoE IPv6 is needed, and keep `wan`, `wan6`, `wan2`, `wan2_6` in the WAN firewall zone.

`files/etc/config/mwan3`: weighted load balance. For 2.5Gb + 1Gb use approximate weights 5:2.

```uci
config globals 'globals'
	option mmx_mask '0x3F00'
	option rtmon_interval '5'

config interface 'wan'
	option enabled '1'
	option family 'ipv4'
	list track_ip '1.1.1.1'
	list track_ip '8.8.8.8'
	option reliability '1'
	option interval '5'
	option timeout '2'
	option down '3'
	option up '3'

config interface 'wan2'
	option enabled '1'
	option family 'ipv4'
	list track_ip '1.0.0.1'
	list track_ip '8.8.4.4'
	option reliability '1'
	option interval '5'
	option timeout '2'
	option down '3'
	option up '3'

config member 'wan_m1_w5'
	option interface 'wan'
	option metric '1'
	option weight '5'

config member 'wan2_m1_w2'
	option interface 'wan2'
	option metric '1'
	option weight '2'

config policy 'balanced_2g5_1g'
	list use_member 'wan_m1_w5'
	list use_member 'wan2_m1_w2'

config rule 'sticky_https'
	option sticky '1'
	option dest_port '443'
	option proto 'tcp'
	option use_policy 'balanced_2g5_1g'

config rule 'default_rule_v4'
	option dest_ip '0.0.0.0/0'
	option use_policy 'balanced_2g5_1g'
```

Add an executable `uci-defaults` helper only for one-time service enablement. Do not restart/reload network from first-boot defaults; the boot sequence will start it from the final config, and an extra reload can race management access:

```sh
#!/bin/sh
/etc/init.d/mwan3 enable 2>/dev/null || true
exit 0
```

Set permissions:

```bash
chmod 0644 files/etc/config/network files/etc/config/firewall files/etc/config/mwan3
chmod 0755 files/etc/uci-defaults/*
```

### 7. Build image

```bash
PATH=~/local-bin:~/local-debs/gawk/usr/bin:$PATH \
make image PROFILE=<profile> FILES=$PWD/../files \
  PACKAGES="mwan3 luci luci-app-mwan3 luci-i18n-mwan3-pt-br ip-full" \
  BIN_DIR=$PWD/../bin 2>&1 | tee ../build.log
```

### 8. Verify generated image

Extract and inspect generated sysupgrade:

```bash
FW=../bin/openwrt-*-sysupgrade.bin
mkdir -p /tmp/verify_fw
rm -rf /tmp/verify_fw_root
tar -xf $FW -C /tmp/verify_fw
unsquashfs -q -d /tmp/verify_fw_root /tmp/verify_fw/*/root || true
file $FW
sha256sum $FW
strings -a $FW | grep -m1 'metadata_version'
cat /tmp/verify_fw/*/CONTROL
```

Verify packages:

```bash
grep -E '^(mwan3|luci|luci-app-mwan3|luci-i18n-mwan3-pt-br|ip-full|firewall4|uhttpd) ' ../bin/*.manifest | sort
```

Verify overlay:

```bash
sed -n '1,220p' /tmp/verify_fw_root/etc/config/network
sed -n '1,260p' /tmp/verify_fw_root/etc/config/mwan3
awk '/config zone/{z++} z==2{print} z==3{exit}' /tmp/verify_fw_root/etc/config/firewall
stat -c '%a %n' /tmp/verify_fw_root/etc/uci-defaults/*
```

### 9. Deliver artifacts and warning

Copy to `~/Downloads` with clear names and write a README including:

- base OpenWrt revision/target/profile;
- supported device string;
- package list;
- port mapping;
- mwan3 policy and weights;
- SHA256 checksums;
- validation commands after boot: `ifstatus wan`, `ifstatus wan2`, `mwan3 status`, `logread | grep -i mwan`, `ip route`, `ip rule`.

Important wording: load balance is per-flow/per-connection, not bonding. A single connection will not become 3.5Gb; multiple flows can use both links.
