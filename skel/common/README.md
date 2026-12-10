<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# skel/common

Settings for the home folder of every VyrnixOS window manager session (Sway,
labwc, i3, Openbox) in the **Vyrnix** theme (dark). Package
`vyrnix-skel-common`; the window-manager packages `vyrnix-skel-sway`,
`-labwc`, `-i3` and `-openbox` depend on it. The contents of `.config/` go to
`/etc/skel/.config/`, which Linux copies into the home folder of **new**
users only. `README.md`, `LICENSE` and `LICENSES/` of this folder do not go
to `/etc/skel`.

Contents of `.config/`:

| Folder/file | Program |
|---|---|
| `gtk-3.0/`, `gtk-4.0/` | GTK theme, icons, cursor, fonts; libadwaita colour overrides (`gtk-4.0/gtk.css`) |
| `qt5ct/`, `qt6ct/`, `kdeglobals` | Qt and KDE programs: Vyrnix colour scheme, Fusion style |
| `kdenliverc` | Kdenlive: colour scheme Vyrnix, skips Kdenlive's Quick Setup (which would force BreezeDark) |
| `falkTX/Carla2.conf` | Carla without its own "Pro" theme, so it uses the Qt palette |
| `foot/`, `alacritty/` | terminals (Wayland, X11), same font and colours |
| `mako/`, `dunst/` | notifications (Wayland, X11), same look |
| `swaylock/` | screen locker of Sway and labwc |
| `wofi/` | program launcher of Sway and labwc |
| `waybar/style.css`, `waybar/scripts/clock.sh` | style and clock of the Sway and labwc panel; the module lists are in the window-manager packages |

Outside `/etc/skel`:

- `schemas/90_vyrnix-skel-common.gschema.override` →
  `/usr/share/glib-2.0/schemas/`: GSettings defaults (theme, icons, cursor,
  fonts, text scaling). Under Wayland GTK 3 and GTK 4 read these, not
  `settings.ini`. Defaults only; a user's own settings win.
- `profile.d/vyrnix-session.sh` → `/etc/profile.d/`: read by greetd before
  every session. Sets `QT_QPA_PLATFORMTHEME=qt5ct:qt6ct` (Qt programs use the
  Vyrnix colours) and, for Wayland compositors, the keyboard layout from
  `localectl set-x11-keymap` or the console keymap, the same order as the
  login screen. Variables already set win.

**Known limit:** the image viewer Loupe paints the area behind images with a
colour built into the program (`#222226`, Loupe 51.2, `src/widgets/image.rs`);
no theme can change it, and we do not patch Arch packages.

Requires `vyrnix-gtk-theme`, `vyrnix-icon-theme`, `vyrnix-qt-theme` and
`vyrnix-kde-theme` (see `theme/`). The colours and comments of the Adwaita
template are based on Adwaita by The GNOME Project.

## License

MIT (see `LICENSE`). Programs, fonts (Adwaita Sans/Mono) and the cursor
theme are only referred to by name, not shipped.
