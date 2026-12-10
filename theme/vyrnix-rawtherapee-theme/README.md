<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# vyrnix-rawtherapee-theme

VyrnixOS theme for RawTherapee 5.13 (Arch package `rawtherapee`).

- `Vyrnix.css` goes to `/usr/share/rawtherapee/themes/`, the only folder
  RawTherapee reads themes from. It is built like RawTherapee's own TooWaGrey
  variants: it loads `TooWaBlue.css` by `@import` (RawTherapee's file,
  unchanged and not copied) and redefines only the colour names TooWaBlue
  offers for this with VyrnixOS palette colours. Accent (selection, tabs,
  sliders, progress) is Vyrnix red.
- **Not changed on purpose:** the file browser background (`bg-image`) stays
  TooWaBlue's neutral grey, because a tinted surround changes how colours in
  a photo are judged.
- `options` goes to `/etc/skel/.config/RawTherapee/` and sets the theme and
  the preview background "middle grey" (`FrameColor=3`). With RawTherapee's
  default "theme-based" the editor would show photos on the Vyrnix panel
  grey.

Existing users choose the theme in Preferences, General, Appearance, and the
preview background with the four small squares above the editor (or key 9).

## License

MIT, see `LICENSE`. `TooWaBlue.css` belongs to RawTherapee
(GPL-3.0-or-later) and is not part of this package.
