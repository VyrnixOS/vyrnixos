<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# vyrnix-base

Files of the package `vyrnix-base`, the base of every VyrnixOS system. The package depends on Arch's `base` and `sudo` plus `vyrnix-keyring` and `vyrnix-mirrorlist`, and adds only the VyrnixOS identity:

| File | Installed as | Purpose |
|---|---|---|
| `os-release` | `/usr/lib/vyrnix/os-release` | VyrnixOS identity (`ID=vyrnixos`, `ID_LIKE=arch`) |
| `vyrnix-os-release` | `/usr/lib/vyrnix/vyrnix-os-release` | makes `/etc/os-release` a relative symlink to the file above |
| `vyrnix-os-release.hook` | `/usr/share/libalpm/hooks/90-vyrnix-os-release.hook` | runs the script after installing or upgrading `vyrnix-base` or `filesystem` |
| `vyrnixos.svg` | `/usr/share/pixmaps/vyrnixos.svg` | the VyrnixOS logo, named in `LOGO=vyrnixos` (same place as Arch's `archlinux-logo`) |

`/usr/lib/os-release` stays Arch's file and is never changed. On Arch, `/etc/os-release` is a symlink created by systemd-tmpfiles only if it is missing; no package owns it. If `/etc/os-release` is a regular file (set by the admin), it is left alone. Removing `vyrnix-base` points `/etc/os-release` back to `../usr/lib/os-release`.

## License

MIT (see `LICENSE`).
