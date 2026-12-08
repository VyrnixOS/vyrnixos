<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# vyrnix-mirrorlist

Server list for the VyrnixOS repository `[vyrnix]`. The package `vyrnix-mirrorlist` installs `vyrnix-mirrorlist` to `/etc/pacman.d/vyrnix-mirrorlist` (a backup file, like Arch's `pacman-mirrorlist`).

The package does **not** change `/etc/pacman.conf`. Add the block from the comment at the top of the file at the end of `pacman.conf` (below the Arch repositories), or let the installer do it.

## License

MIT (see `LICENSE`).
