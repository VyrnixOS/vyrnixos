<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# Third-Party Notices: skel/sway

## sway – Standard-Konfiguration

- **Projekt:** sway
- **Upstream:** <https://github.com/swaywm/sway>
- **Version:** 1.12 (Arch-Paket `sway 1:1.12-4`)
- **Lizenz:** MIT, Copyright (c) 2016-2017 Drew DeVault
- **Betroffene Dateien:** `.config/sway/config.d/50-vyrnix-theme.conf`
- **Übernommen:** der Kommentarblock „Status Bar: Read `man 5 sway-bar` …“ und der `bar { … }`-Block aus der Standard-Config.
- **Änderungen:** umbenannt (vorher `theme-snippet.conf`), Fensterfarben (`client.*`) auf die VyrnixOS-Palette umgestellt, SPDX-Kopf ergänzt.

## Hinweis zu den übrigen Dateien

`waybar/config.jsonc` ist eine eigene Konfiguration (MIT). Die gemeinsamen Einstellungen (GTK, Qt, foot, mako, wofi, swaylock, Waybar-Stil) liegen seit Theme 0.3.0 in `skel/common/` (Paket `vyrnix-skel-common`), ebenfalls eigene Arbeit (MIT).
