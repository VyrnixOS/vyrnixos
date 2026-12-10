<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# skel/i3

i3 part of the VyrnixOS home-folder template (package `vyrnix-skel-i3`, on
top of `vyrnix-skel-common`). The contents of `.config/` go to
`/etc/skel/.config/` (new users only).

- `i3/config`: i3's own default configuration with Super as modifier and
  the Vyrnix look (BSD-3-Clause, changes in `THIRD-PARTY-NOTICES.md`):
  window and bar colours, Adwaita Sans, gaps, background picture, dmenu in
  Vyrnix colours, alacritty, polkit agent, Super+Escape lock, Super+N files.
- `i3status/config`: status line in Vyrnix colours (volume, CPU, memory,
  disk, battery, clock; no IP addresses).

Terminal (alacritty), notifications (dunst) and GTK/Qt come from
`vyrnix-skel-common`.

## License

Own files MIT (see `LICENSE`); `i3/config` keeps i3's BSD-3-Clause license
(see `THIRD-PARTY-NOTICES.md`, `LICENSES/`).
