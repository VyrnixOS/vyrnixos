<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# desktop: package `vyrnix-desktop-common` and the session sources

| Path | What | Installed as |
|---|---|---|
| `keys.toml` | the one key table of sway, i3, openbox and labwc; `tools/vyrnix_desktop.py` writes the key blocks in `skel/` from it | `/usr/share/doc/vyrnix-desktop-common/keys.toml` |
| `session/environment/`, `session/autostart/` | sources of the `environment/` and `autostart/` folders of the four window managers (`all/`, `wayland/` or `x11/`, then the window manager); `tools/vyrnix_desktop.py` copies them into `skel/<wm>/` | (through `vyrnix-skel`) |
| `bin/vyrnix-session` | starts a window manager: reads `environment/`, starts it with `vyrnix-autostart`; X11 on a console through `startx` | `/usr/bin/` |
| `bin/vyrnix-autostart` | runs `~/.config/<wm>/autostart/*` in name order; `NAME.off` is skipped | `/usr/bin/` |
| `bin/vyrnix-screenshot` | `screen` or `area`, Wayland (grim, slurp) and X11 (maim, slop) | `/usr/bin/` |
| `bin/vyrnix-idle-guard` | runs a command only if no audio is playing or recording (screen lock) | `/usr/bin/` |
| `bin/vyrnix-keyboard` | writes `/etc/X11/xorg.conf.d/00-keyboard.conf` from `/etc/vconsole.conf` (fallback `/etc/locale.conf`) through systemd's `kbd-model-map`; `--dry-run`, `--if-missing` | `/usr/bin/` |
| `bin/vyrnix-sessions` | writes the login screen entries of the installed window managers to `/var/lib/vyrnix/sessions/` | `/usr/bin/` |
| `bin/vyrnix-fetch` | `vyrnix-fetch claude` installs or updates Claude Desktop and Claude Code from Anthropic's signed source; `--check` only shows versions | `/usr/bin/` |
| `fetch/claude/` | PKGBUILD templates for it; version, file and checksum come from the signed index | `/usr/share/vyrnix/fetch/claude/` |
| `applications/` | menu entry for it | `/usr/share/applications/` |
| `sessions/` | templates of those entries, with the file names of Arch's entries | `/usr/share/vyrnix/sessions/` |
| `hooks/` | pacman hooks for the keyboard layout and the session list | `/usr/share/libalpm/hooks/` |
| `tests/run-tests.sh` | tests with fake systems (keyboard, session list, autostart) and a fake signed source (vyrnix-fetch) | (`check()`) |

## Login screen: each window manager once

ReGreet (0.5.0, `src/sysutil.rs`) reads `xsessions/` and `wayland-sessions/`
along `XDG_DATA_DIRS`, takes the first file of a name, hides entries with
`Hidden` or `NoDisplay`, and does not check `TryExec`. Its parser
(`freedesktop_entry_parser` 2.0.1) skips everything before the first `[`,
and a file it cannot parse stops the whole list, so the templates have no
`[` in their comments (checked by the tests).

`vyrnix-greeter` puts `/var/lib/vyrnix/sessions` first. `vyrnix-sessions`
copies a template there only when its `TryExec` program is installed. So
`sway.desktop` of VyrnixOS (Exec `vyrnix-session sway`) is shown instead of
Arch's `sway.desktop`, and nothing is shown for a window manager that is
not installed. Arch's `i3-with-shmlog.desktop` is hidden. Desktop
environments keep their own entries.

## Keyboard layout

`vyrnix-keyboard` looks up `KEYMAP` of `/etc/vconsole.conf` in
`/usr/share/systemd/kbd-model-map` (the table `localectl` uses) and writes
layout, model, variant and options like `systemd-localed`. Without a row
it tries the first part of the keymap, then the language of `LANG` in the
table's language column. The pacman hook calls it with `--if-missing`, so
a layout set with `localectl set-x11-keymap` or by hand stays. Xorg,
`vyrnix-greeter` and `/etc/profile.d/vyrnix-session.sh` read the file.

**Way back:** `vyrnix-keyboard` saves an overwritten file as
`00-keyboard.conf.vyrnix-<date-time>` next to it; copy it back, or delete
the file to return to the console keymap.

## License

MIT (see `LICENSE`).
