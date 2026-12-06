<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# tools

Scripts that generate, recolour and check the Vyrnix theme. Run them from
the repository root with Python 3. They need PyGObject (GTK 3/4); the Qt
check optionally uses PyQt5.

| Script | Purpose |
|---|---|
| `palette.py` | the binding VyrnixOS palette (dark), used by all scripts |
| `gen_qt_kde.py` | regenerates the `qt5ct`/`qt6ct` palettes, `Vyrnix.colors` and `skel/…/kdeglobals` |
| `extract_gtk3.py` | extracts the Adwaita CSS compiled into libgtk-3 |
| `cssparse.py` | small GTK CSS parser (selector, property, colour positions) |
| `recolor_gtk3.py` | recolours the GTK 3 CSS by role (property + selector context), colour values only |
| `recolor_apps.py` | one-time recolouring of the application configs from the Adwaita state (documents the mapping) |
| `coloronly_diff.py` | shows changes between two Git states that are not colour values |
| `check.py` | acceptance checks (old hex values, palette colours only, names, SPDX, parsers) |
| `gtk3_probe.py` | renders a GTK 3 widget sample off-screen as PNG for a visual check |
| `vyrnix_icons.py` | builds `theme/vyrnix-icon-theme` from the installed Papirus (`inventory`, `copy`, `recolor`, `index`, `check`) |

Examples:

```sh
python3 tools/check.py                          # acceptance checks
python3 tools/vyrnix_icons.py check             # icon theme only (also part of check.py)
python3 tools/gen_qt_kde.py                     # regenerate the Qt/KDE colour schemes
python3 tools/coloronly_diff.py <old> WORKTREE  # show non-colour changes only
```
