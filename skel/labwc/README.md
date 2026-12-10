<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# skel/labwc

labwc part of the VyrnixOS home-folder template (package `vyrnix-skel-labwc`,
on top of `vyrnix-skel-common` and `vyrnix-openbox-theme`). The contents of
`.config/` go to `/etc/skel/.config/` (new users only).

- `labwc/rc.xml`: theme `vyrnix-openbox-theme`, icons, Adwaita Sans, gaps;
  labwc's default key and mouse bindings stay (`<default />`), plus
  Super+Space programs (wofi), Super+Escape lock (swaylock), Super+N files
  (Nautilus).
- `labwc/menu.xml`: desktop menu (right click): programs, terminal, files,
  reload, lock, log out.
- `labwc/autostart`: background picture (or colour), waybar, mako, swayidle
  with swaylock, polkit agent, `dex` for `/etc/xdg/autostart`.
- `waybar/labwc.jsonc`: the Vyrnix panel for labwc, with workspaces and a
  window list on the left; same style as under Sway.

Keyboard layout and Qt colours come from `/etc/profile.d/vyrnix-session.sh`
(`vyrnix-skel-common`).

## License

MIT, own work (see `LICENSE`); no file of labwc's examples is copied.
