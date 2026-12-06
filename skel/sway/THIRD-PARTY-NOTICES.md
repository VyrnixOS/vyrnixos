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

foot, mako, waybar, wofi, swaylock, qt5ct/qt6ct, GTK-`settings.ini` und `kdeglobals` (erzeugt von `tools/gen_qt_kde.py`) sind eigene Konfigurationen (MIT). Programme, Schriften (Adwaita Sans/Mono) und das Cursor-Theme werden nur über ihre Namen referenziert, nicht mitgeliefert. Als Qt-Stil dient das in Qt enthaltene `Fusion`.
