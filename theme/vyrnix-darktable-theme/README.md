<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# vyrnix-darktable-theme

VyrnixOS theme for darktable 5.6 (Arch package `darktable`).

- `vyrnix.css` goes to `/usr/share/darktable/themes/`, next to darktable's own
  themes. It loads darktable's base theme `darktable.css` and its font chunk
  `chunk-fonts.css` by `@import` (they stay darktable's files, unchanged and
  not copied) and redefines only colour names from `darktable.css` with
  VyrnixOS palette colours: panels, module boxes, sliders, buttons, fields,
  tooltips, graph frames and colour labels. Selected text is Vyrnix red.
- **Not changed on purpose:** the surround of photos (darkroom, lighttable,
  thumbnails, film strip, timeline, print view) stays darktable's neutral
  grey. A tinted surround changes how colours in a photo are judged;
  `darktable.css` itself notes that the darkroom background must be middle
  grey. The red, green and blue of graphs keep their meaning too.
- The template for new users that selects the theme, `/etc/skel/.config/darktable/darktablerc-common`, is part of the package `vyrnix-skel` since version 0.1.1 of this package (source `skel/common/.config/darktable/darktablerc-common`).

Existing users choose the theme in darktable's preferences (General, Theme)
or set `ui_last/theme=vyrnix` in `~/.config/darktable/darktablerc-common`
while darktable is closed.

## License

MIT, see `LICENSE`. The imported files belong to darktable
(GPL-3.0-or-later) and are not part of this package.
