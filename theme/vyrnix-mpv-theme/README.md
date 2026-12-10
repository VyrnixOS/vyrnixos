<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# vyrnix-mpv-theme

VyrnixOS colours for mpv's built-in on-screen controls (Arch package `mpv`).

The files go to `/etc/mpv/script-opts/`, mpv's system-wide configuration
folder (mpv 0.42 searches the user folder first, then `/etc/mpv`:
`options/path.c`, `config_dirs`). The option names are documented in mpv's
manual:

| File | Script | Colours |
|---|---|---|
| `osc.conf` | on-screen controller | bar bg0_h, seek bar and timecode red_l, buttons fg1, title fg0 |
| `console.conf` | console and selection menus | focused item fg0 on red, matches yellow_l, border gray |
| `context_menu.conf` | context menu | focused item fg0 on red, disabled gray, border gray |

The video itself, subtitles and OSD messages are not touched.

A user's own file with the same name in `~/.config/mpv/script-opts/`
replaces the system file completely (mpv reads only the first file it
finds). The files are marked as configuration in the package, so local
changes in `/etc/mpv/script-opts/` survive updates.

## License

MIT, see `LICENSE`.
