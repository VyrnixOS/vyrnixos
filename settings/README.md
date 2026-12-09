<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# vyrnix-settings

Run-time settings of VyrnixOS, installed by the package `vyrnix-settings`, which every VyrnixOS kernel pulls in. Only drop-in files, no Arch file is changed. Removing the package restores Arch's defaults at the next boot. Every value is commented in its file.

| File | Installed as | What |
|---|---|---|
| `70-vyrnix-settings.conf` | `/usr/lib/sysctl.d/70-vyrnix-settings.conf` | memory and swap (page cluster, compaction, watermark boost), split-lock mitigation |
| `vyrnix-settings.tmpfiles` | `/usr/lib/tmpfiles.d/vyrnix-settings.conf` | CPU boost, transparent huge pages defrag, MGLRU working-set protection |
| `60-vyrnix-settings.rules` | `/usr/lib/udev/rules.d/60-vyrnix-settings.rules` | CPU governor `performance`, I/O scheduler BFQ and read-ahead for hard disks and SD cards |
| `vyrnix-sched-tunables.service` | `/usr/lib/systemd/system/` | EEVDF start values; skipped on kernels with BORE |
| `50-vyrnix-settings.cmdline` | `/etc/cmdline.d/50-vyrnix-settings.conf` | kernel options `threadirqs nowatchdog rcutree.enable_rcu_lazy=0` for unified kernel images |

A file with the same name in `/etc/sysctl.d/`, `/etc/tmpfiles.d/` or `/etc/udev/rules.d/` overrides the one in `/usr/lib/`.

## License

MIT (see `LICENSE`).
