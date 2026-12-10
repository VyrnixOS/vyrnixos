<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# vyrnix-greeter

Graphical login screen of VyrnixOS, installed by the package `vyrnix-greeter`. It uses three Arch packages unchanged: **greetd** (login daemon), **ReGreet** (GTK 4 greeter) and **cage** (kiosk compositor, runs only until you log in). ReGreet lists Wayland sessions (`/usr/share/wayland-sessions`, e.g. sway, labwc) and X11 sessions (`/usr/share/xsessions`, e.g. i3, openbox) and remembers the last user and session.

Only drop-in files: Arch's `/etc/greetd/config.toml`, `/etc/greetd/regreet.toml` and `/etc/pam.d/greetd` stay untouched and unused while this package is installed.

| File | Installed as | What |
|---|---|---|
| `10-vyrnix-greeter.conf` | `/usr/lib/systemd/system/greetd.service.d/` | starts greetd with `--config /etc/greetd/vyrnix.toml` |
| `vyrnix.toml` | `/etc/greetd/vyrnix.toml` | greetd: tty1, greeter command, text-mode fallback (commented) |
| `vyrnix-greeter` | `/usr/lib/vyrnix-greeter/vyrnix-greeter` | sets the keyboard layout and cursor, starts cage with ReGreet |
| `vyrnix-greetd.pam` | `/etc/pam.d/vyrnix-greetd` | PAM service of the login: Arch's `greetd` file plus GNOME Keyring |
| `vyrnix-regreet.toml` | `/etc/greetd/vyrnix-regreet.toml` | ReGreet: background, theme, icons, cursor, font, power commands, X11 prefix, clock |
| `vyrnix-regreet.css` | `/etc/greetd/vyrnix-regreet.css` | Vyrnix colours and the translucent bar style of waybar |
| `backgrounds/1.jpg` | `/usr/share/backgrounds/vyrnix/1.jpg` | background picture |

## Use

```
systemctl enable greetd     # login screen from the next boot on
systemctl disable greetd    # back to the console login on tty1
```

- **Keyboard:** the layout for the password comes from `localectl set-x11-keymap` (for example `de`), otherwise from the console keymap in `/etc/vconsole.conf`.
- **X11 sessions** need `xorg-server` and `xorg-xinit` (ReGreet starts them with `startx`).
- **If the greeter does not start** (graphics driver): press Ctrl+Alt+F2, log in on the console, then `systemctl disable --now greetd`. Or switch to the text-mode greeter: install `greetd-tuigreet` and use the commented `command` line in `/etc/greetd/vyrnix.toml`.
- **Keyring:** with `gnome-keyring` installed, the login password also unlocks the "login" keyring (own PAM service `vyrnix-greetd`), so programs using the Secret Service do not ask for it again. The keyring password must equal the login password.
- **Logs:** `/var/log/regreet/log`, `journalctl -u greetd`.

## License

MIT (see `LICENSE`), including the background picture (own work of the VyrnixOS project).
