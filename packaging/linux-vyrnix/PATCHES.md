<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# Kernel patches of `linux-vyrnix`

Patch list decided on 2026-12-08 (patches from CachyOS and Liquorix), BORE as default since 2026-12-09. The `*.patch` files lie next to the PKGBUILD, because makepkg finds local sources only there (by file name). Every file starts with a comment header (source URL, commit or tag, authors); below it is the unchanged output of the source (`git format-patch`, `git diff` of a CachyOS merge, or the author's patch file). No AUR sources. Checked on 2026-12-08 against kernel.org Linux 7.3.7: P1–P8 apply in this order without fuzz, P9 applies on top of P1–P7. On 2026-12-09 the first BORE build failed: P1 makes `update_protect_slice()` use `normalized_sysctl_sched_base_slice`, which BORE 7.0.0 (written for 7.3-rc2, before P1) removes under `CONFIG_SCHED_BORE`; the author has no newer patch for 7.3. P10, the first own patch, closes this gap with BORE's own pattern and no new logic; P1–P7, P9, P10 apply without fuzz (checked 2026-12-09). P10 is dropped once BORE covers `update_protect_slice()`.

**Update to 7.3.11 (2026-12-29):** P2, P4 and P9 no longer applied. P4 and P9 are now their authors' current versions; P2 comes from CachyOS's 7.3.10 merge with one hunk moved by VyrnixOS, because 7.3.11 added a line next to it (same result as zen-kernel `v7.3.11-zen1`). P1, P3, P5–P7 and P10 are unchanged. All built patches apply to 7.3.11 in order without fuzz. `config.x86_64` is Arch's configuration of 7.3.11.arch1-2.

**7.3.11-2 (2027-01-01):** P11 and P12 added, unchanged patches from mainline Linux by the driver's author. Without them the driver reads and writes the wrong settings of a Scarlett Solo, 2i2 or 4i4 4th Gen with current firmware (seen on a 2i2 with firmware 2452). Both are tagged for the stable kernels, but were not in 7.3.y on 2027-01-01; they are dropped as soon as the stable kernel contains them (the build then stops, because they no longer apply). They touch only `sound/usb/mixer_scarlett2.c`, so the order with P8–P10 does not matter.

| File | Nr. | What | Source | Built |
|---|---|---|---|---|
| `0001-eevdf-fixes.patch` | P1 | 3 EEVDF fixes (Vincent Guittot) | CachyOS/linux `7.3/sched` | always |
| `0002-bbr3.patch` | P2 | BBRv3 as module, default stays cubic | CachyOS/linux tag `cachyos-7.3.10-1`, merge `34dbffab2d`; one hunk moved for 7.3.11 | always |
| `0003-evdev-call-rcu.patch` | P3 | evdev: `call_rcu` when detaching a client | CachyOS/linux `7.3/cachy` `1e648d7592` | always |
| `0004-finish-task-switch-inline.patch` | P4 | `finish_task_switch()` always inline | CachyOS/linux `7.3/fixes` `002485ba38`, as merged in `a2ec251285` (tag `cachyos-7.3.10-1`) | always |
| `0005-amd-private-color.patch` | P5 | `AMD_PRIVATE_COLOR` as Kconfig option | CachyOS/linux `7.3/cachy` `b194f33596` | always |
| `0006-hdmi-vrr-allm.patch` | P6 | HDMI 2.1 VRR/ALLM for AMD (9 commits) | CachyOS/linux `7.3/hdmi` | always |
| `0007-x86-64-isa-level.patch` | P7 | `X86_64_VERSION` (v1–v4) | zen-kernel signed tag `v7.3.7-zen1`, `390b019bba` | always |
| `0008-o3.patch` | P8 | `-O3` with `-mno-avx2 -fno-tree-vectorize` | zen-kernel `v7.3.7-zen1`, `f41afe67ac`, `bf1b4f5943` | `_o3=yes` |
| `0009-bore.patch` | P9 | BORE 7.0.6 (stable, 2026-12-22) | firelzrd/bore-scheduler `84da188d86` | `_sched=bore` |
| `0010-bore-eevdf-fixes.patch` | P10 | BORE on top of P1: `update_protect_slice()` gets the same `#ifdef CONFIG_SCHED_BORE` that BORE puts into `set_protect_slice()` | own (VyrnixOS), decision 2026-12-09 | `_sched=bore` |
| `0011-scarlett2-port-counts.patch` | P11 | Scarlett driver: config sets may override port counts (needed by P12) | mainline Linux `2992cc5b646f` | always |
| `0012-scarlett2-gen4-firmware-2449.patch` | P12 | Scarlett Solo, 2i2 and 4i4 4th Gen: right settings offsets for firmware 2449 and newer (4i4: 2432 and newer) | mainline Linux `848a68e764a7` | always |

The zen-kernel tag `v7.3.7-zen1` is signed by Jan Alexander Steffens (heftig), key `83BC 8889 351B 5DEB BB68 416E B8AC 0860 0F10 8CDF` (fetched by WKD from archlinux.org, same fingerprint as in Arch's `linux` PKGBUILD); check with `git verify-tag v7.3.7-zen1`.
