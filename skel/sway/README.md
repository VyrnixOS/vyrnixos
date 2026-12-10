<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# skel/sway

Sway part of the VyrnixOS home-folder template (package `vyrnix-skel-sway`,
on top of `vyrnix-skel-common`). The contents of `.config/` go to
`/etc/skel/.config/` (new users only).

- `sway/config.d/50-vyrnix-theme.conf`: window colours, borders, gaps, title
  font and the waybar as bar; loaded with `include` from the main
  configuration.
- `waybar/config.jsonc`: module list of the Sway panel (workspaces, mode,
  scratchpad, clock, audio, CPU, temperature, backlight, battery, tray);
  its style is `waybar/style.css` from `vyrnix-skel-common`.

GTK, Qt, terminal, notifications, lock screen and launcher are in
`vyrnix-skel-common` (`skel/common/`).

## License

Own files MIT (see `LICENSE`); the derived file keeps its upstream license
(see `THIRD-PARTY-NOTICES.md`).
