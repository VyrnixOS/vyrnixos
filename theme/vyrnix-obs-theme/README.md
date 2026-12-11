<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# vyrnix-obs-theme

VyrnixOS theme for OBS Studio 33 (Arch package `obs-studio`).

- `Yami_Vyrnix.ovt` goes to `/usr/share/obs/obs-studio/themes/`, next to
  OBS's own themes. It is a variant theme of OBS's base theme Yami, the way
  OBS recommends building custom themes, and only overrides Yami's colour
  variables: greys with the VyrnixOS greys, Yami's blue accent with Vyrnix
  red (as in the GTK theme), text with the VyrnixOS light tones, links with
  Vyrnix blue and purple. OBS's status colours (recording, warnings,
  errors) keep their meaning.
- The template for new users that selects the theme, `/etc/skel/.config/obs-studio/user.ini`, is part of the package `vyrnix-skel` since version 0.1.1 of this package (source `skel/common/.config/obs-studio/user.ini`).

Existing users choose "Vyrnix" in Settings, Appearance, Theme.

## License

MIT, see `LICENSE`. Yami.obt belongs to OBS Studio (GPL-2.0-only per the Arch package) and
is not part of this package.
