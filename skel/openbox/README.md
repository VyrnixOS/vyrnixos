<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# skel/openbox

Openbox part of the VyrnixOS home-folder template (package
`vyrnix-skel-openbox`, on top of `vyrnix-skel-common` and
`vyrnix-openbox-theme`). The contents of `.config/` go to
`/etc/skel/.config/` (new users only).

- `openbox/rc.xml`: Openbox's own default configuration with the theme
  `vyrnix-openbox-theme`, Adwaita Sans and the same program keys as labwc
  and i3: Super+Return terminal, Super+Space programs (dmenu), Super+N and
  Super+E files, Super+Escape lock (GPL-2.0-or-later, changes in
  `THIRD-PARTY-NOTICES.md`).
- `openbox/menu.xml`: desktop menu (right click): programs, terminal,
  files, Openbox settings, reload, lock, log out.
- `openbox/autostart`: background picture (or colour), tint2, polkit agent,
  xss-lock with i3lock. Openbox starts `/etc/xdg/autostart` itself.
- `tint2/tint2rc`: panel at the top in the style of the Vyrnix waybar.

## License

Own files MIT (see `LICENSE`); `openbox/rc.xml` keeps Openbox's
GPL-2.0-or-later license (see `THIRD-PARTY-NOTICES.md`, `LICENSES/`).
