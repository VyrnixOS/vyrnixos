<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# vyrnix-gimp-theme

VyrnixOS look for GIMP 3: the theme "Vyrnix" and the VyrnixOS splash image.

| Part | Installed as | What it does |
|---|---|---|
| GIMP system extension | `/usr/lib/gimp/3.0/extensions/org.vyrnixos.extension.vyrnix-theme/` | GIMP runs system extensions by default. The extension adds a theme folder and a splash folder (`GIMP::theme-path`, `GIMP::splash-path` in the metainfo). |
| Theme "Vyrnix" | `…/themes/Vyrnix/gimp.css` | Sets the colour names of GIMP's Default theme to the VyrnixOS palette, then loads Default's dark styles from Arch's `gimp` unchanged. Red marks selected rows, the checked tool and tab, and progress bars. Symbolic icons take the text colour. |
| Splash image | `…/splashes/vyrnix.png` | Logo and word mark on the darkest background. GIMP takes splash images from extensions first. |

No file of Arch's `gimp` is changed.

## Choosing the theme

GIMP has no system-wide drop-in for settings, and `/etc/gimp/3.0/gimprc`
belongs to Arch. A preset `~/.config/GIMP/3.2/gimprc` from `/etc/skel` was
tried and dropped: when the folder exists, GIMP skips its first-run setup
(about 20 user folders and the migration of older settings). So the theme
is chosen once: Edit > Preferences > Interface > Theme > Vyrnix. The splash
image needs no choice.

## Rebuild and check

    python3 tools/vyrnix_gimp.py splash   # SVG -> PNG
    python3 tools/vyrnix_gimp.py check    # palette, metainfo, PNG up to date

## License

MIT, see `LICENSE`. GIMP's Default theme, which the CSS loads, is part of
Arch's `gimp` and not in this package.
