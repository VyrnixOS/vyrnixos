<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->
# vyrnix-de-style

The Vyrnix look for desktop environments: colors, icons, window frames and
wallpaper as defaults. Layout, menus, keys and behaviour stay as each project
delivers them, no file of Arch is replaced, and whatever a user sets wins.

- `root/`: package `vyrnix-de-style`, shared by all desktops
- one folder per desktop: files of the package `vyrnix-de-<name>`
- `src-enlightenment/`: sources of the binary files in `enlightenment/`:
  `edje_cc vyrnix.edc vyrnix.edj` with `vyrnix.jpg` beside it,
  `eet -e vyrnix.pal pal vyrnix.pal.src 1`, `eet -e base.cfg config base.cfg.src 1`

Window frames, palette and the themes derived from LXQt and Cinnamon are
written by `tools/vyrnix_de_style.py`. Licenses: header of each file and
`REUSE.toml`.
