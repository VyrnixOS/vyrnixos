<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# Third-Party Notices: skel/openbox

## Openbox – default configuration

- **Project:** Openbox
- **Upstream:** <https://openbox.org/>
- **Version:** 3.6.1 (Arch package `openbox 3.6.1-14`, file `/etc/xdg/openbox/rc.xml`)
- **License:** GPL-2.0-or-later; Copyright (C) 2002 Dana Jansens, Copyright (C) 2004 Mikael Magnusson (README of Openbox)
- **Affected file:** `.config/openbox/rc.xml`
- **Changes** (each marked `VyrnixOS:` in the file):
  - SPDX header instead of the "Do not edit" note.
  - Theme `vyrnix-openbox-theme` instead of Clearlooks.
  - Font Adwaita Sans 10 in all six places, instead of sans 8/9.
  - The Konqueror binding on W-e replaced by Super+Return alacritty,
    Super+Space dmenu, Super+N and Super+E Nautilus, and Super+Escape i3lock.

## Other files

`openbox/menu.xml`, `openbox/autostart` and `tint2/tint2rc` are our own
configurations (MIT); they do not use the examples of Openbox or tint2.
