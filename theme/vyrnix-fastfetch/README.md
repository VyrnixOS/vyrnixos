<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# vyrnix-fastfetch

VyrnixOS logo and colours for fastfetch (Arch package `fastfetch`).

fastfetch has no built-in VyrnixOS logo and falls back to Arch's because
`/etc/os-release` says `ID_LIKE=arch`. This package adds:

- `vyrnixos.txt` → `/usr/share/vyrnix-fastfetch/vyrnixos.txt`: the VyrnixOS
  logo (ring, V, dot) in terminal block characters, 24 columns by 12 rows,
  written by `tools/vyrnix_fastfetch.py make` from the geometry of
  `base/vyrnixos.svg`; `check` (run by `tools/check.py`) keeps it in step.
  `$1`, `$2`, `$3` are fastfetch's colour slots.
- `config.jsonc` → `/etc/xdg/fastfetch/config.jsonc`, where fastfetch looks
  after the user's folders: the logo file with red, fg0 and red_l, keys in
  red_l, title in bold fg0. The module list is fastfetch's own default list
  (a config file without one shows no modules). Marked as configuration in
  the package, so local changes survive updates.

A user's own `~/.config/fastfetch/config.jsonc` replaces the system file
completely; to keep the logo there, use
`"logo": {"type": "file", "source": "/usr/share/vyrnix-fastfetch/vyrnixos.txt"}`.

No file of Arch's `fastfetch` is changed.

## License

MIT, see `LICENSE`.
