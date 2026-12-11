<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# Third-Party Notices: skel (package vyrnix-skel)

## Openbox – default configuration

- **Project:** Openbox
- **Upstream:** <https://openbox.org/>
- **Version:** 3.6.1 (Arch package `openbox 3.6.1-14`, file `/etc/xdg/openbox/rc.xml`)
- **License:** GPL-2.0-or-later; Copyright (C) 2002 Dana Jansens, Copyright (C) 2004 Mikael Magnusson (README of Openbox)
- **Affected file:** `openbox/.config/openbox/rc.xml`
- **Changes** (each marked `VyrnixOS:` in the file):
  - SPDX header instead of the "Do not edit" note.
  - Theme `vyrnix-openbox-theme` instead of Clearlooks.
  - Font Adwaita Sans 10 in all six places, instead of sans 8/9.
  - The Konqueror binding on W-e and the binding W-d (show desktop)
    replaced by the VyrnixOS key block between `BEGIN vyrnix-keys` and
    `END vyrnix-keys`, written by `tools/vyrnix_desktop.py` from
    `desktop/keys.toml` (the same keys in all four window managers).

## Other files

All other files of `skel/` are our own work (MIT), including the sway and
i3 configurations (written new on 2026-12-11, not based on the example
configurations of sway or i3), `openbox/menu.xml`, the labwc files and the
`environment/` and `autostart/` folders.
