<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# skel/sway

Vorlage für ein Home-Verzeichnis einer VyrnixOS-Sway-Sitzung mit dem Theme **Vyrnix** (Dark). Inhalt von `.config/` später nach `/etc/skel/.config/`. Die Dateien `README.md`, `LICENSE`, `LICENSES/` und `THIRD-PARTY-NOTICES.md` dieses Ordners gehören **nicht** nach `/etc/skel`.

Enthalten: falkTX/Carla2.conf (Carla ohne eigenes „Pro“-Theme, nutzt dann die Qt-Palette von qt5ct), foot, gtk-3.0/gtk-4.0 (inkl. libadwaita-Overrides `gtk-4.0/gtk.css`), kdeglobals, kdenliverc (Farbschema Vyrnix, überspringt Kdenlives Quick Setup, das sonst BreezeDark erzwingt), mako, qt5ct, qt6ct, sway (`config.d/50-vyrnix-theme.conf`, wird über `include` aus der Haupt-Config geladen), swaylock, waybar, wofi.

Außerdem: `schemas/90_vyrnix-skel-sway.gschema.override` kommt nach `/usr/share/glib-2.0/schemas/` und setzt die GSettings-Voreinstellungen (Theme, Icons, Cursor, Schriften, Textskalierung). Unter Wayland lesen GTK 3 und GTK 4 diese Werte aus GSettings und nicht aus `settings.ini`. Es sind nur Voreinstellungen, eigene Einstellungen des Benutzers haben Vorrang.

**Bekannte Grenze:** Der Bildbetrachter Loupe malt die Fläche hinter Bildern mit einer fest im Programm hinterlegten Farbe (`#222226`, Loupe 51.2, `src/widgets/image.rs`). Sie lässt sich per Theme nicht ändern, und Arch-Pakete patchen wir nicht.

Voraussetzungen: die Pakete `vyrnix-gtk-theme`, `vyrnix-qt-theme` und `vyrnix-kde-theme` (siehe `theme/`) sowie die Abhängigkeiten in `docs/packages.txt`. Die Farben und Kommentare der Adwaita-Vorlage sind based on Adwaita by The GNOME Project.

## Lizenz

Eigene Dateien stehen unter MIT (siehe `LICENSE`). Abgeleitete Dateien behalten ihre Upstream-Lizenz (siehe `THIRD-PARTY-NOTICES.md`).
