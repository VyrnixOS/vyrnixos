<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# Third-Party Notices: skel/i3

## i3 – default configuration

- **Project:** i3
- **Upstream:** <https://i3wm.org/>, <https://github.com/i3/i3>
- **Version:** 4.25.1 (Arch package `i3-wm 4.25.1-1`, file `/etc/i3/config`)
- **License:** BSD-3-Clause, Copyright © 2009, Michael Stapelberg and contributors
- **Affected file:** `.config/i3/config`
- **Changes** (each marked `VyrnixOS:` in the file):
  - SPDX header added.
  - `set $mod Mod4` and `Mod1` replaced by `$mod`, as i3-config-wizard does.
  - Font `pango:Adwaita Sans 9` instead of `monospace 8`.
  - `nm-applet` no longer started a second time (dex starts it).
  - i3lock with the Vyrnix background colour.
  - alacritty instead of i3-sensible-terminal.
  - dmenu with Vyrnix colours.
  - Bar at the top with Vyrnix colours.
  - `exec i3-config-wizard` and its comment removed.
  - A section "VyrnixOS: look and session programs" appended: polkit agent,
    background, two key bindings, borders, gaps, window colours.

## Other files

`i3status/config` is our own configuration (MIT); it does not use the
i3status example configuration.
