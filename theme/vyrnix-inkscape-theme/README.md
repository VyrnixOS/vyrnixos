<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# vyrnix-inkscape-theme

VyrnixOS settings for Inkscape 1.4 (Arch package `inkscape`).

Inkscape takes its GTK theme and icon theme from the system, so the window
already uses `vyrnix-gtk-theme` and `vyrnix-icon-theme`. This package only
presets what Inkscape keeps in the user's own settings:

| Setting | Value | Why |
|---|---|---|
| Welcome screen "Appearance" | System Default (`theme="system"`) | Inkscape's default "Colorful" stores Adwaita and its multicolor icons on the first start |
| Splash image | off (`showsplash="0"`) | decision 2026-12-10 |
| Canvas of new documents | page bg0_h (shown only, opacity 0), border gray, desk bg1 | VyrnixOS colours, built like Inkscape's own "Dark" canvas preset |

Installed as `/etc/skel/.config/inkscape/preferences.xml`, so it reaches new
users. Inkscape merges the file with its built-in defaults (it checks for an
existing `preferences.xml` in `src/preferences.cpp`). The package also ships
the empty folders Inkscape would create in a new profile (`extensions`,
`fonts`, `icons`, `keys`, `palettes`, `templates`), because Inkscape skips
creating them when `preferences.xml` already exists.

No file of Arch's `inkscape` is changed, and nothing of Inkscape is copied:
the file holds only setting names and VyrnixOS colours.

## License

MIT, see `LICENSE`.
