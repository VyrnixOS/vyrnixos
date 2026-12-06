<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# Third-Party Notices: vyrnix-gtk-theme

## GTK 3 – Adwaita-Stylesheet

- **Projekt:** GTK (The GNOME Project)
- **Upstream:** <https://gitlab.gnome.org/GNOME/gtk> (Zweig `gtk-3-24`)
- **Version:** 3.24.52 (Arch-Paket `gtk3 1:3.24.52-2`). Die Datei wurde aus der in `libgtk-3.so` eingebetteten Ressource `/org/gtk/libgtk/theme/Adwaita/gtk-contained-dark.css` ausgelesen.
- **Lizenz:** LGPL-2.1-or-later
- **Betroffene Dateien:** `gtk-3.0/gtk.css`
- **Änderungen:** Farben auf die VyrnixOS-Palette umgestellt (1290 Farbwerte, Zuordnung nach Rolle), SPDX-Kopf ergänzt. Selektoren, Größen, Abstände, Radien und Animationen sind unverändert.

## gnome-themes-extra – index.theme

- **Projekt:** gnome-themes-extra (The GNOME Project, archiviert)
- **Upstream:** <https://gitlab.gnome.org/Archive/gnome-themes-extra>
- **Version:** 3.28 (Arch-Paket `gnome-themes-extra 1:3.28-1`)
- **Lizenz:** LGPL-2.1-or-later
- **Betroffene Dateien:** `index.theme`
- **Änderungen:** umbenannt (`Name=Vyrnix`, `GtkTheme=vyrnix-gtk-theme`), `Comment` neu, übersetzte `Name[..]`/`Comment[..]` entfernt, SPDX-Kopf ergänzt.

## libadwaita – Named Colors (nur Schnittstelle)

- **Projekt:** libadwaita (The GNOME Project)
- **Upstream:** <https://gitlab.gnome.org/GNOME/libadwaita>
- **Version:** 1.10.0
- **Lizenz:** LGPL-2.1-or-later
- **Betroffene Dateien:** `gtk-4.0/gtk.css`
- **Hinweis:** Es wird kein Code übernommen. Die Datei verwendet nur die öffentlichen Namen der libadwaita-Farbvariablen (z. B. `window_bg_color`) mit eigenen Werten. Sie ist daher eine eigene Datei unter MIT.
