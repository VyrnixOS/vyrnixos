<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# vyrnix-libreoffice-theme

The VyrnixOS look for LibreOffice: a dark colour scheme from the Vyrnix palette and the icon set **Vyrnix**. Package: `vyrnix-libreoffice-theme`.

| Part | File (installed) | What it does |
|---|---|---|
| Colour scheme `VyrnixOS` | `/usr/lib/libreoffice/share/registry/vyrnix.xcd` | dark page (`bg0_h`), text `fg1`, links red, grids and marks in palette colours; set as default |
| Icon set `Vyrnix (SVG)` | `/usr/lib/libreoffice/share/config/images_vyrnix_svg.zip` | LibreOffice's Breeze Dark icons, recoloured to the palette; set as default |
| No splash screen | `/usr/lib/libreoffice/program/fundamental.override.ini` | `Logo=0`: LibreOffice starts without its loading window. LibreOffice reads this file before Arch's `sofficerc`; Arch ships no such file. A comment line in it must not contain `=` |
| Widgets | (none) | buttons, menus and dialogs come from the GTK theme `vyrnix-gtk-theme` |

All three are new files next to Arch's; no file of `libreoffice-fresh` or `libreoffice-still` is changed. `vyrnix.xcd` only sets defaults: anything chosen in Tools > Options (Application Colors, View > Icon theme) is stored in the user profile and wins.

## Rebuild

In the repository root, with `libreoffice-fresh` installed (its icon sets are the source, read only):

- `python3 tools/vyrnix_libreoffice.py icons`: `icons/` and `REUSE.toml`
- `python3 tools/vyrnix_libreoffice.py xcd`: `registry/vyrnix.xcd` from `tools/palette.py`
- `python3 tools/vyrnix_libreoffice.py check`: only palette colours, all links resolve, no icon missing compared with Colibre Dark, `vyrnix.xcd` matches the generator

The PKGBUILD zips `icons/` into `images_vyrnix_svg.zip` (sorted, fixed timestamps).

## How the icons are recoloured

Only colour values change, never paths, shapes, file names or links. Breeze Dark's colours with a clear role are mapped explicitly (`ROLE` in the tool): the symbol colour `#eff0f1` becomes `fg1`, Breeze's highlight blue `#3daee9` the Vyrnix primary red `#e0524d`, Breeze red (delete, error) the destructive orange `#e8874f`. All other colours are mapped by role class: greys by lightness onto the background and foreground scale, coloured values onto the accent of the nearest hue, the normal shade for surfaces and the light one for lines and symbols. Pink and magenta go to purple, so they stay apart from the primary red.

Breeze Dark lacks 592 of the icons that Colibre Dark has; LibreOffice would show the light Colibre icons for them. They are taken from Colibre Dark (CC0-1.0) and recoloured the same way. Links that are already broken in LibreOffice's own sets (10, for example a target ending in `.pn`) are left as they are.

## License

- Icons from Breeze Dark and `icons/links.txt`: GPL-2.0-or-later (Breeze icon theme, KDE Visual Design Group, as shipped in LibreOffice).
- Icons from Colibre Dark: CC0-1.0. Which files these are is listed in `REUSE.toml`.
- Own files (`vyrnix.xcd`, `fundamental.override.ini`, `README.md`, `THIRD-PARTY-NOTICES.md`, the tool): MIT, see `LICENSE`.

Details: `THIRD-PARTY-NOTICES.md`.
