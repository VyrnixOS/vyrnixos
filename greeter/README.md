<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# vyrnix-greeter

Graphical login screen of VyrnixOS, installed by the package `vyrnix-greeter`. It uses three Arch packages unchanged: **greetd** (login daemon), **ReGreet** (GTK 4 greeter) and **cage** (kiosk compositor, runs only until you log in). ReGreet lists Wayland sessions (`wayland-sessions/`) and X11 sessions (`xsessions/`) along `XDG_DATA_DIRS` and remembers the last user and session. `vyrnix-greeter` puts `/var/lib/vyrnix/sessions` first: there `vyrnix-sessions` (package `vyrnix-desktop-common`) keeps one entry per installed VyrnixOS window manager, with the file name of Arch's entry (`sway.desktop`, `labwc.desktop`, `i3.desktop`, `openbox.desktop`). ReGreet takes the first file of a name and hides entries with `Hidden`/`NoDisplay` (ReGreet 0.5.0, `src/sysutil.rs`), so each window manager appears once and starts through `vyrnix-session`; Arch's `i3-with-shmlog.desktop` is hidden. All other sessions keep their name and command: at every start `vyrnix-greeter-sessions` writes a copy of their entries to the runtime folder of the login screen and adds only what ReGreet leaves out. No file of Arch is changed; if the list cannot be written, ReGreet reads Arch's entries directly. `tests/run-tests.sh` checks both scripts.

Only drop-in files: Arch's `/etc/greetd/config.toml`, `/etc/greetd/regreet.toml` and `/etc/pam.d/greetd` stay untouched and unused while this package is installed.

| File | Installed as | What |
|---|---|---|
| `10-vyrnix-greeter.conf` | `/usr/lib/systemd/system/greetd.service.d/` | starts greetd with `--config /etc/greetd/vyrnix.toml` |
| `vyrnix.toml` | `/etc/greetd/vyrnix.toml` | greetd: tty1, greeter command, text-mode fallback (commented) |
| `vyrnix-greeter` | `/usr/lib/vyrnix-greeter/vyrnix-greeter` | sets the keyboard layout, cursor and session folders, starts cage with ReGreet |
| `vyrnix-greeter-sessions` | `/usr/lib/vyrnix-greeter/` | writes the list of all other sessions at every start: `DesktopNames` becomes `XDG_CURRENT_DESKTOP`, entries with the same name are told apart |
| `vyrnix-first-config` | `/usr/lib/vyrnix-greeter/` | copies the example configuration of bspwm or River Classic before its first start (lists in `/usr/share/vyrnix/first-config/`, from the meta packages) |
| `vyrnix-greetd.pam` | `/etc/pam.d/vyrnix-greetd` | PAM service of the login: Arch's `greetd` file plus GNOME Keyring |
| `vyrnix-regreet.toml` | `/etc/greetd/vyrnix-regreet.toml` | ReGreet: background, theme, icons, cursor, font, power commands, X11 prefix, clock |
| `gtk-settings.ini` | `/usr/share/vyrnix/greeter/gtk-4.0/settings.ini` | GTK settings of the login screen only: size of the mouse pointer (works around a GTK bug that draws it far too large), font rendering |
| `vyrnix-regreet.css` | `/etc/greetd/vyrnix-regreet.css` | Vyrnix colours and the translucent bar style of waybar |

## Use

```
sudo vyrnix-login greetd    # the same with vyrnix-desktop-base, switches off another login screen
systemctl enable greetd     # login screen from the next boot on
systemctl disable greetd    # back to the console login on tty1
```

- **Keyboard:** the layout for the password comes from `/etc/X11/xorg.conf.d/00-keyboard.conf` (written by `localectl set-x11-keymap` or `vyrnix-keyboard`), otherwise from the console keymap in `/etc/vconsole.conf`.
- **Background:** `/usr/share/backgrounds/vyrnix.jpg` from `vyrnix-backgrounds`.
- **X11 sessions** need `xorg-server` and `xorg-xinit` (ReGreet starts them with `startx`).
- **If the greeter does not start** (graphics driver): press Ctrl+Alt+F2, log in on the console, then `systemctl disable --now greetd`. Or switch to the text-mode greeter: install `greetd-tuigreet` and use the commented `command` line in `/etc/greetd/vyrnix.toml`.
- **Keyring:** with `gnome-keyring` installed, the login password also unlocks the "login" keyring (own PAM service `vyrnix-greetd`), so programs using the Secret Service do not ask for it again. The keyring password must equal the login password.
- **Logs:** `/var/log/regreet/log`, `journalctl -u greetd`.

## License

MIT (see `LICENSE`).
