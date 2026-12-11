<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# vyrnix-code-theme

VyrnixOS colour theme "Vyrnix" for Code - OSS (Arch package `code`).

- `package.json` and `themes/vyrnix-color-theme.json` go to
  `/usr/lib/code/extensions/vyrnix-theme/`, next to the colour themes that
  come with Code - OSS, as a built-in extension. Nothing has to be
  downloaded from an extension marketplace.
- Both files are written by `tools/vyrnix_code.py make` from
  `tools/palette.py`; `tools/vyrnix_code.py check` (run by `tools/check.py`)
  makes sure they match. The keys are the documented names of the VS Code
  theme colour reference and TextMate scopes; the mapping is our own and
  copies no other theme.
- Window parts in the VyrnixOS greys, accent (buttons, active tab, badges,
  selection in lists) Vyrnix red, syntax in the light palette colours. The
  integrated terminal uses the same colours as alacritty on VyrnixOS.
- The template for new users that selects the theme, `/etc/skel/.config/Code - OSS/User/settings.json`, is part of the package `vyrnix-skel` since version 0.1.1 of this package (source `skel/common/.config/Code - OSS/User/settings.json`).

Existing users choose "Vyrnix" with File, Preferences, Theme, Color Theme
(Ctrl+K Ctrl+T).

## License

MIT, see `LICENSE`.
