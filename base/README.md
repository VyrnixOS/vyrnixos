<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# vyrnix-base

Files of the package `vyrnix-base`, the base of every VyrnixOS system. The package depends on Arch's `base` and `sudo`, `vyrnix-keyring` and `vyrnix-mirrorlist`, and since 0.2.0 on:

- **maths libraries:** `blas-openblas`, `blas64-openblas`, `openblas64` (optimised BLAS/LAPACK; they replace Arch's reference `blas`, `cblas`, `lapack`, `lapacke`, pacman asks once);
- **archivers:** `7zip`, `unrar`, `zip`, `unzip`, `zstd`, `xz`, `lz4`, `lrzip`, `cpio`, `unarchiver`;
- **measuring:** `stress-ng`, `sysbench`, `fio`, `hyperfine`, `rt-tests`, `perf`, `turbostat`, `cpupower`, `lm_sensors`, `smartmontools`, `nvme-cli`, `dmidecode`, `lshw`, `inxi`, `iperf3`, `powertop` (no auto-tune, no service), `usbutils`, `pciutils`;
- **command line:** `git`, `rsync`, `wget`, `curl`, `man-db`, `less`, `bat`, `fd`, `ripgrep`, `tree`, `ncdu`;
- **shells:** `vyrnix-zsh`, `vyrnix-bash` and the Powerline fonts (`powerline-fonts`) for the prompt;
- **hardware detection:** `vyrnix-hwdetect`.
- **security:** `vyrnix-security`: AppArmor with Arch's profiles and the ufw firewall, on from the start.

It adds only the VyrnixOS identity as files:

| File | Installed as | Purpose |
|---|---|---|
| `os-release` | `/usr/lib/vyrnix/os-release` | VyrnixOS identity (`ID=vyrnixos`, `ID_LIKE=arch`) |
| `vyrnix-os-release` | `/usr/lib/vyrnix/vyrnix-os-release` | makes `/etc/os-release` a relative symlink to the file above |
| `vyrnix-os-release.hook` | `/usr/share/libalpm/hooks/90-vyrnix-os-release.hook` | runs the script after installing or upgrading `vyrnix-base` or `filesystem` |
| `vyrnixos.svg` | `/usr/share/pixmaps/vyrnixos.svg` | the VyrnixOS logo, named in `LOGO=vyrnixos` (same place as Arch's `archlinux-logo`) |

`/usr/lib/os-release` stays Arch's file and is never changed. On Arch, `/etc/os-release` is a symlink created by systemd-tmpfiles only if it is missing; no package owns it. If `/etc/os-release` is a regular file (set by the admin), it is left alone. Removing `vyrnix-base` points `/etc/os-release` back to `../usr/lib/os-release`.

## Default shell of new users

New users get **zsh** (decision 2026-12-11), bash stays installed and set up the same way. `useradd` takes the default shell from `/etc/default/useradd`, a file of Arch's `shadow`; VyrnixOS does not change it. Instead:

- **Installer:** sets the shell when it creates the user (Calamares `users` module: `userShell: /usr/bin/zsh` in `users.conf`).
- **By hand:** `useradd -m -s /usr/bin/zsh <name>`, or `chsh -s /usr/bin/zsh` for an existing user. Whoever wants zsh as the default for every later `useradd` sets it with `sudo useradd -D -s /usr/bin/zsh` (this is the admin's own change of that file; pacman keeps it on updates because the file is a backup file of `shadow`).

## License

MIT (see `LICENSE`).
