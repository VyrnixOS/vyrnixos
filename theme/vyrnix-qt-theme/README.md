<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# vyrnix-qt-theme

Qt-Farbschema **Vyrnix** (Dark) für qt5ct und qt6ct, erzeugt von `tools/gen_qt_kde.py` aus der VyrnixOS-Palette.

- `qt5ct/colors/vyrnix.conf`: Qt5-Palette (21 Farbrollen)
- `qt6ct/colors/vyrnix.conf`: Qt6-Palette (22 Farbrollen, inkl. Accent)

Installation (später als Paket): nach `/usr/share/qt5ct/colors/` bzw. `/usr/share/qt6ct/colors/`. Die Configs in `skel/common` verweisen auf genau diese Pfade. Als Widget-Stil ist `Fusion` (in Qt enthalten) eingestellt, der die Palette vollständig übernimmt.

## Lizenz

Alle Dateien sind eigene Dateien und stehen unter MIT (siehe `LICENSE`). Abgeleitete Dateien würden ihre Upstream-Lizenz behalten, dieses Paket enthält aber keine.
