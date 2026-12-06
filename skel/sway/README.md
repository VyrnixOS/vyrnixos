<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# skel/sway

Vorlage für ein Home-Verzeichnis einer VyrnixOS-Sway-Sitzung mit dem Theme **Vyrnix** (Dark). Inhalt von `.config/` später nach `/etc/skel/.config/`. Die Dateien `README.md`, `LICENSE`, `LICENSES/` und `THIRD-PARTY-NOTICES.md` dieses Ordners gehören **nicht** nach `/etc/skel`.

Enthalten: foot, gtk-3.0/gtk-4.0 (inkl. libadwaita-Overrides `gtk-4.0/gtk.css`), kdeglobals, kdenliverc (Farbschema Vyrnix, überspringt Kdenlives Quick Setup, das sonst BreezeDark erzwingt), mako, qt5ct, qt6ct, sway (`config.d/50-vyrnix-theme.conf`, wird über `include` aus der Haupt-Config geladen), swaylock, waybar, wofi.

Voraussetzungen: die Pakete `vyrnix-gtk-theme`, `vyrnix-qt-theme` und `vyrnix-kde-theme` (siehe `theme/`) sowie die Abhängigkeiten in `docs/packages.txt`. Die Farben und Kommentare der Adwaita-Vorlage sind based on Adwaita by The GNOME Project.

## Lizenz

Eigene Dateien stehen unter MIT (siehe `LICENSE`). Abgeleitete Dateien behalten ihre Upstream-Lizenz (siehe `THIRD-PARTY-NOTICES.md`).
