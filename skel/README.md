<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# skel: package `vyrnix-skel`

The VyrnixOS settings for the home folder of every user, for all four
window managers (sway, labwc, i3, Openbox) and the programs VyrnixOS ships,
in the **Vyrnix** theme (dark). One package, installed whatever window
manager is installed (decision "Skel", 2026-12-11). It replaces the earlier
packages `vyrnix-skel-common`, `-sway`, `-labwc`, `-i3`, `-openbox` and
`vyrnix-inkscape-theme`.

The `.config/` folders of `common/`, `sway/`, `labwc/`, `i3/` and
`openbox/` all go to `/etc/skel/.config/`. Linux copies `/etc/skel` into
the home folder of **new** users only; existing users take the settings
with `vyrnix-skel-update` (below).

## Contents

| Folder | What |
|---|---|
| `common/.config/gtk-3.0`, `gtk-4.0` | GTK theme, icons, cursor, fonts; libadwaita colours |
| `common/.config/qt5ct`, `qt6ct`, `kdeglobals` | Qt and KDE programs: Vyrnix colour scheme |
| `common/.config/alacritty` | terminal of all four window managers |
| `common/.config/rofi` | program launcher (Super+D) |
| `common/.config/dunst` | notifications; colours in `dunstrc.d/50-vyrnix-colors.conf` |
| `common/.config/waybar` | panel of sway and labwc: style, colours, scripts for clock, temperature, GPU, battery |
| `common/.config/polybar` | panel of i3 and Openbox, same modules and scripts |
| `common/.config/picom` | compositor of i3 and Openbox: no effects, only vsync |
| `common/.config/swaylock` | lock screen of sway and labwc |
| `common/.config/btop`, `Code - OSS`, `obs-studio`, `darktable`, `RawTherapee`, `inkscape`, `kdenliverc`, `falkTX` | select the VyrnixOS theme of each program (the themes are in `vyrnix-*-theme`) |
| `sway/.config/sway`, `i3/.config/i3` | main configuration, `config.d/` (keys, colours, look) |
| `openbox/.config/openbox`, `labwc/.config/labwc` | `rc.xml` (theme, keys), `menu.xml` |
| `<wm>/.config/<wm>/environment/` | variables, read by `vyrnix-session <wm>` |
| `<wm>/.config/<wm>/autostart/` | start scripts, run in name order by `vyrnix-autostart <wm>` |

Outside `/etc/skel`:

- `common/schemas/90_vyrnix-skel-common.gschema.override` →
  `/usr/share/glib-2.0/schemas/`: GSettings defaults (theme, icons, cursor,
  fonts). Under Wayland GTK reads these, not `settings.ini`. A user's own
  settings win.
- `common/profile.d/vyrnix-session.sh` → `/etc/profile.d/`: Qt platform
  theme and the Wayland keyboard layout for every session.
- `bin/vyrnix-skel-update` → `/usr/bin/`.

Not in this package: `/etc/skel/.bashrc`, `.bash_profile`, `.bash_logout`
(Arch's `bash`), `.zshrc` and `.zprofile` (`vyrnix-zsh`).

## Written files

Some files are written by `tools/vyrnix_desktop.py` and must not be edited
by hand; `tools/check.py` checks that they match their sources:

- keys of all four window managers from `desktop/keys.toml`
  (`config.d/40-vyrnix-keys.conf` of sway and i3, the block between
  `BEGIN vyrnix-keys` and `END vyrnix-keys` in both `rc.xml`)
- colours from the Vyrnix palette (`tools/palette.py`):
  `45-vyrnix-colors.conf`, `waybar/colors.css`, `rofi/colors.rasi`,
  `polybar/colors.ini`, `dunst/dunstrc.d/50-vyrnix-colors.conf`
- `environment/` and `autostart/` of each window manager, copied from
  `desktop/session/` (`all/`, `wayland/` or `x11/`, then the window
  manager's own folder)

## Your own changes

Change the files in your home folder; the template in `/etc/skel` is not
read again. Best in new files that are read after ours: e.g.
`~/.config/sway/config.d/60-mine.conf`, `~/.config/<wm>/environment/60-mine.conf`,
`~/.config/<wm>/autostart/60-mine.sh`. Rename an autostart script to
`NAME.off` to switch it off.

## Taking the template: `vyrnix-skel-update`

    vyrnix-skel-update --dry-run              # what would change, with diff
    vyrnix-skel-update                        # copy, after one question
    vyrnix-skel-update .config/waybar         # only one part

It copies only files of `vyrnix-skel` into your own home folder, never for
other users and never as root. Before it overwrites a file it saves it in
`~/.local/state/vyrnix/skel-backup-<date-time>/`; `added.txt` there lists
the files that were new.

**Way back:** `vyrnix-skel-update --restore ~/.local/state/vyrnix/skel-backup-<date-time>`
puts the saved files back and removes the new ones. By hand:
`cp -a ~/.local/state/vyrnix/skel-backup-<date-time>/. ~/` (then delete
`~/added.txt` and the files listed in it).

## License

Own files MIT (see `LICENSE`). `openbox/.config/openbox/rc.xml` keeps
Openbox's GPL-2.0-or-later (see `THIRD-PARTY-NOTICES.md`, `LICENSES/`).
Programs, fonts and themes are only referred to by name, not shipped.
