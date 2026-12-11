<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# vyrnix-settings

Run-time settings of VyrnixOS, installed by the package `vyrnix-settings`, which every VyrnixOS kernel pulls in. Only drop-in files, no Arch file is changed. Removing the package restores Arch's defaults at the next boot. Every value is commented in its file.

| File | Installed as | What |
|---|---|---|
| `70-vyrnix-settings.conf` | `/usr/lib/sysctl.d/70-vyrnix-settings.conf` | memory and swap (swappiness 10, dirty page limits, page cluster, compaction, watermark boost), split-lock mitigation, NMI watchdog off |
| `vyrnix-settings.tmpfiles` | `/usr/lib/tmpfiles.d/vyrnix-settings.conf` | CPU boost, firmware power profile `performance`, transparent huge pages defrag, MGLRU working-set protection |
| `60-vyrnix-settings.rules` | `/usr/lib/udev/rules.d/60-vyrnix-settings.rules` | CPU governor and energy preference `performance` (on mains and battery), I/O scheduler BFQ and read-ahead for hard disks and SD cards, no USB autosuspend for audio devices |
| `vyrnix-sched-tunables.service` | `/usr/lib/systemd/system/` | EEVDF start values; skipped on kernels with BORE |
| `50-vyrnix-settings.cmdline` | `/etc/cmdline.d/50-vyrnix-settings.conf` | kernel options `threadirqs nowatchdog rcutree.enable_rcu_lazy=0` for unified kernel images |

## Kernel and scheduler

The VyrnixOS kernel `linux-vyrnix` depends on this package, so the settings are active as soon as the kernel is installed. The kernel uses the BORE scheduler by default; BORE and these settings belong together (BORE handles interactive tasks, these files the governor, memory and I/O). The EEVDF start values are only written on kernels without BORE.

## Pro-audio

- `threadirqs` (kernel option) makes interrupt handlers prioritisable.
- Real-time priority and locked memory come from Arch's package `realtime-privileges` (group `realtime`: `rtprio 98`, `memlock unlimited`). This package adds no limits of its own, also not for the group `audio`. Users who make music must be in the group `realtime` (`usermod -aG realtime <user>`; later the installer does this).
- USB audio devices are never autosuspended.

## Power management

The governor is `performance` on mains and on battery; the firmware keeps the hardware within its limits. The firmware power profile (`/sys/firmware/acpi/platform_profile`, on laptops) is set to `performance` as well, also on battery: many laptops set their power limits per profile and start in `balanced`, which can halve the sustained power of the processor. Firmware without a `performance` profile keeps its own. Power daemons that change the governor or the energy preference conflict with this package: `power-profiles-daemon`, `tlp`, `auto-cpufreq`. Arch's `cpupower.service` is not needed.

A file with the same name in `/etc/sysctl.d/`, `/etc/tmpfiles.d/` or `/etc/udev/rules.d/` overrides the one in `/usr/lib/`.

## License

MIT (see `LICENSE`).
