<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# vyrnix-btop-theme

VyrnixOS colour theme for btop (Arch package `btop`).

- `vyrnix.theme` goes to `/usr/share/btop/themes/`, where btop looks for
  system themes. It sets every colour key of btop's built-in default theme
  (`src/btop_theme.cpp`, `Default_theme`, btop 1.4.8) to a colour of the
  VyrnixOS palette. The background is left empty, so btop shows the
  terminal's own background (foot: bg0_h).
- The template for new users that selects the theme, `/etc/skel/.config/btop/btop.conf`, is part of the package `vyrnix-skel` since version 0.1.1 of this package (source `skel/common/.config/btop/btop.conf`).

Existing users choose the theme in btop's options menu (`o`, "Color theme")
or copy the template: `cp -n /etc/skel/.config/btop/btop.conf ~/.config/btop/`.

No file of Arch's `btop` is changed, and nothing of btop is copied: the files
hold only btop's key names and VyrnixOS colours.

## License

MIT, see `LICENSE`.
