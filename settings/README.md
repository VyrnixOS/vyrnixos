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
| `60-vyrnix-settings.rules` | `/usr/lib/udev/rules.d/60-vyrnix-settings.rules` | CPU governor and energy preference `performance` (on mains and battery), I/O scheduler BFQ and read-ahead for hard disks and SD cards, no USB autosuspend for audio devices, `/dev/cpu_dma_latency` for the logged-in user |
| `vyrnix-sched-tunables.service` | `/usr/lib/systemd/system/` | EEVDF start values; skipped on kernels with BORE |
| `50-vyrnix-settings.cmdline` | `/etc/cmdline.d/50-vyrnix-settings.conf` | kernel options `threadirqs nowatchdog rcutree.enable_rcu_lazy=0` for unified kernel images |
| `50-vyrnix-settings.grub` | `/etc/default/grub.d/50-vyrnix-settings.cfg` | the same options for GRUB; `grub-mkconfig` reads the folder after `/etc/default/grub` |
| `60-vyrnix-realtime.limits` | `/etc/security/limits.d/60-vyrnix-realtime.conf` | real-time priority, locked memory and nice for every normal user |

## Kernel and scheduler

The VyrnixOS kernel `linux-vyrnix` depends on this package, so the settings are active as soon as the kernel is installed. The kernel uses the BORE scheduler by default; BORE and these settings belong together (BORE handles interactive tasks, these files the governor, memory and I/O). The EEVDF start values are only written on kernels without BORE.

## Pro-audio

- `threadirqs` (kernel option) makes interrupt handlers prioritisable.
- Every normal user has real-time priority and locked memory (`rtprio 98`, `memlock unlimited`, `nice -11`, decision 2026-12-16), also users created later. The values are those of Arch's package `realtime-privileges`, which is installed as a dependency and gives them to the group `realtime`; `60-vyrnix-realtime.conf` gives them to the user numbers 1000 to 60513, so nobody has to join a group. To take them back, comment its lines out.
- USB audio devices are never autosuspended.

## Power management

The governor is `performance` on mains and on battery; the firmware keeps the hardware within its limits. The firmware power profile (`/sys/firmware/acpi/platform_profile`, on laptops) is set to `performance` as well, also on battery: many laptops set their power limits per profile and start in `balanced`, which can halve the sustained power of the processor. Firmware without a `performance` profile keeps its own. Power daemons that change the governor or the energy preference conflict with this package: `power-profiles-daemon`, `tlp`, `auto-cpufreq`. Arch's `cpupower.service` is not needed.

A file with the same name in `/etc/sysctl.d/`, `/etc/tmpfiles.d/` or `/etc/udev/rules.d/` overrides the one in `/usr/lib/`.

## License

MIT (see `LICENSE`).
