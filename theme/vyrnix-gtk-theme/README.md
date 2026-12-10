<!--
SPDX-FileCopyrightText: 2026 The VyrnixOS Authors <https://vyrnixos.org>
SPDX-License-Identifier: MIT
-->

# vyrnix-gtk-theme

GTK-Theme **Vyrnix** (Dark) für VyrnixOS, based on Adwaita by The GNOME Project.

- `gtk-3.0/gtk.css`: Adwaita-dark-Stylesheet aus GTK 3.24.52. Nur die Farben sind auf die VyrnixOS-Palette umgestellt, Layout, Größen und Selektoren sind unverändert.
- `gtk-4.0/gtk.css`: ausschließlich `@define-color`-Overrides der libadwaita-Named-Colors. Für libadwaita-Apps muss dieselbe Datei auch unter `~/.config/gtk-4.0/gtk.css` liegen (siehe `skel/common`).
- `index.theme`: Metadaten, Anzeigename `Vyrnix`.

Installation (später als Paket): Ordner nach `/usr/share/themes/vyrnix-gtk-theme/` und `gtk-theme-name=vyrnix-gtk-theme` setzen (unter Wayland zählt `org.gnome.desktop.interface gtk-theme` in GSettings; die Voreinstellung dafür liefert `vyrnix-skel-common`, siehe `skel/common/README.md`).

## Lizenz

Eigene Dateien stehen unter MIT (siehe `LICENSE`). Abgeleitete Dateien (`gtk-3.0/gtk.css`, `index.theme`) behalten ihre Upstream-Lizenz LGPL-2.1-or-later (siehe `LICENSES/` und `THIRD-PARTY-NOTICES.md`).
